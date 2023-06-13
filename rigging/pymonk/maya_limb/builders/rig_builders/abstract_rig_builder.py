from abc import abstractmethod

import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.abstract_builder import \
    AbstractBuilder
from smks_core.rigging.pymonk.maya_limb.builders.mod_builders\
    .abstract_mod_builder import AbstractModBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    PymelLimbAttributeError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property, item_limb_property


class AbstractRigBuilder(AbstractBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractRigBuilder, self).__init__(pymel_limb, limb_settings)

    all_anim_set = item_root_limb_property('all_anim_set', None)
    limb_anim_set = item_limb_property('limb_anim_set', None)

    @property
    def controller_sets(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.ANIM_SETS)

    @staticmethod
    def get_limb_extended_skin_joints(limb):
        """
        Return an extended list of skin_joints with tip_joint (if
        any) as
        last element of the list even though it's not a skin_joint
        strictly
        speaking.
        :return: (self.skin_joints + self.tip_joint)
        :rtype: list
        """
        LOGGER.debug(f'Getting limb {limb}\'s extended_skin_joints...')
        extended_skin_joints = list(limb.get_skin_joints())
        try:
            if limb.get_tip_joint():
                extended_skin_joints.append(limb.get_tip_joint())
            else:
                raise ValueError(f'Expected a tip_joint from limb {limb}, '
                                 f'got {limb.get_tip_joint()}.')
        except PymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        LOGGER.debug(f'{limb} extended_skin_joints: {extended_skin_joints}')
        return extended_skin_joints

    def _get_best_skin_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        try:
            parent_pymel_limb = self.parent_pymel_limb
        except Exception as e:
            LOGGER.debug(str(e))
            return self.global_skin_grp
        try:
            return self.get_limb_extended_skin_joints(parent_pymel_limb)[-1]
        except PymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        try:
            return parent_pymel_limb.get_skin_joints()[-1]
        except PymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        return self.global_skin_grp

    def _get_best_fk_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        try:
            parent_pymel_limb = self.parent_pymel_limb
        except Exception as e:
            LOGGER.debug(str(e))
            return self.global_skin_grp
        try:
            return parent_pymel_limb.get_fk_joints()[-1]
        except PymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        return self._get_best_skin_joint_parent()

    def _get_first_anim_parent(self):
        """
        Return the best suitable parent for base controller
        :return: best suitable parent for base controller
        :rtype: pm.nt.Transform
        """
        parent_pymel_limb = self.parent_pymel_limb
        if parent_pymel_limb is None:
            return self.global_anim_grp
        elif not self.parent_controllers:
            # self.init_anim_grp()
            return self.global_anim_grp
        else:
            best_fk_parent = parent_pymel_limb.get_best_fk_anim_parent()
            if best_fk_parent:
                return parent_pymel_limb.get_best_fk_anim_parent()
        return self.fly_controller

    def _set_anim_display_mode(self):
        visible = (self.global_anim_grp, self.global_msh_grp)
        for grp in visible:
            grp.v.set(True)
        hidden = (self.global_guides_root_grp, self.global_system_grp)
        for grp in hidden:
            grp.v.set(False)

    def _create_anim_set(self, attributes=(AttributesEnum.FK_ANIMS,)):
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}Creating {self.pymel_limb} '
                     f'{self.builder_type} anim sets...')
        controller_sets = []
        for attr_name in attributes:
            LOGGER.debug(f'{ind.nt(1)}- {attr_name}')
            try:
                controller_sets.append(self._create_controller_set(attr_name))
            except PymelLimbAttributeError as e:
                LOGGER.debug(str(e))
        try:
            pm.sets(self.limb_anim_set, addElement=controller_sets)
        except PymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            name = self.naming_convention.get_name(self.pymel_limb.label,
                                                   'set', self.side_name,
                                                   extra_part='anim')
            self.limb_anim_set = pm.sets(controller_sets, n=name)
        finally:
            pm.sets(self.all_anim_set, addElement=self.limb_anim_set)

    def _get_negated_attr(self, attr_to_negate):
        """
        Return an attribute which value is equal to: -1 * attr_to_negate.
        :param attr_to_negate: numeric attribute which value you wish to value
        negated.
        :type attr_to_negate: pm.Attribute
        :return: new node output attribute which value is equal to -1 * given
        attr_to_negate
        :rtype: pm.Attribute
        """
        negate_mdl = self._create_node('multDoubleLinear',
                                       extra_part=f'{attr_to_negate}_negate')
        pm.connectAttr(attr_to_negate, negate_mdl.input1)
        negate_mdl.input2.set(-1)
        return negate_mdl.output

    def _get_reversed_attr(self, attr_to_reverse):
        """
        Return an attribute which value is equal to: 1 - attr_to_reverse.
        :param attr_to_reverse: numeric attribute which value you wish to value
        reversed.
        :type attr_to_reverse: pm.Attribute
        :return: new node output attribute which value is equal to:
        1 - attr_to_reverse
        :rtype: pm.Attribute
        """
        reverse = self._create_node('reverse',
                                    extra_part=f'{attr_to_reverse}_negate')
        pm.connectAttr(attr_to_reverse, reverse.inputX)
        return reverse.outputX

    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
