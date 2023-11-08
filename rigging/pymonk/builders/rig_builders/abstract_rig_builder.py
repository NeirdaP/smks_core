from abc import abstractmethod

import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.builders.abstract_builder import \
    AbstractBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MissingPymelLimbAttributeError, \
    NoLimbAnimSetError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_root_limb_property, item_limb_property


class AbstractRigBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = (AttributesEnum.SKIN_JOINTS,
                          AttributesEnum.LEADER_SKIN_JOINTS,
                          AttributesEnum.FOLLOWER_SKIN_JOINTS,
                          AttributesEnum.LEADER_ANIM_NULLS,
                          AttributesEnum.LEADER_ANIMS,
                          AttributesEnum.FOLLOWER_ANIMS,
                          AttributesEnum.BEND_SYSTEM_GROUPS,
                          AttributesEnum.IK_SNAP,
                          AttributesEnum.IK_JOINTS,
                          AttributesEnum.IK_HANDLES,
                          AttributesEnum.FK_JOINTS,
                          AttributesEnum.FK_ANIMS,
                          AttributesEnum.IK_ANIMS,
                          AttributesEnum.SYSTEM_NODES,
                          AttributesEnum.ANIM_SETS,
                          AttributesEnum.FK,
                          AttributesEnum.IK,
                          AttributesEnum.LEADERS_DISPLAY,
                          AttributesEnum.FOLLOWERS_DISPLAY)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    all_anim_set = item_root_limb_property('all_anim_set', None)
    limb_anim_set = item_limb_property('limb_anim_set', None)
    system_grp = item_limb_property(AttributesEnum.SYSTEM_GRP, None)

    @property
    def controller_sets(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.ANIM_SETS)

    @property
    def tip_guide(self):
        return self.pymel_limb.get_tip_guide()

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
        LOGGER.debug(f'Getting limbs {limb}\'s extended_skin_joints...')
        extended_skin_joints = list(limb.get_skin_joints())
        try:
            extended_skin_joints.append(limb.get_tip_joint())
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        LOGGER.debug(f'{limb} extended_skin_joints: {extended_skin_joints}')
        return extended_skin_joints

    def _initialize_attribute(self, attribute_model, dv=None):
        """
        Check if queried attribute exists or add it.
        :param attribute_model:
        :param dv:
        :return:
        """
        try:
            attr = self.pymel_limb.get_attribute(attribute_model)
            if dv:
                _dv = attr.get(dv=True)
                if dv != _dv:
                    raise RuntimeError(f'Expected dv: {dv}, got: {_dv}.')
            return attr
        except MissingPymelLimbAttributeError:
            return self.pymel_limb.add_limb_attribute(attribute_model, dv=dv)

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
        except (MissingPymelLimbAttributeError, IndexError) as e:
            LOGGER.debug(str(e))
        try:
            return parent_pymel_limb.get_skin_joints()[-1]
        except (MissingPymelLimbAttributeError, IndexError) as e:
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
        except MissingPymelLimbAttributeError as e:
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

    def _create_anim_type_sets(self, anim_type_attributes):
        """
        Return a list of sets, created from a list of given anim_controller
        types such as fk_anim, ik_anim, etc...
        :return: list of anim controllers sets (one for each anim_type_attribute)
        :rtype: list
        """
        ind = Indent(0)
        anim_type_sets = []
        for anim_type_attribute in anim_type_attributes:
            try:
                anim_type_set = self._create_anim_type_set(anim_type_attribute)
                anim_type_sets.append(anim_type_set)
            except MissingPymelLimbAttributeError as e:
                LOGGER.info(str(e))
        return anim_type_sets

    def _create_limb_anim_set(self, anim_type_sets):
        """
        Create a set for the entire limbs, including all sets in anim_type_sets.
        :param anim_type_sets: list of selectionSets
        :type anim_type_sets: list, tuple
        :return: limbs objectSet
        :rtype: pm.ObjectSet
        """
        for anim_type_set in anim_type_sets:
            if not isinstance(anim_type_set, pm.nt.ObjectSet):
                raise TypeError(f'Expected an ObjectSet, got: '
                                f'{type(anim_type_set)}')
        name = self.naming_convention.get_name(self.pymel_limb.label,
                                               'set', self.side_name,
                                               extra_part='anim')
        self.limb_anim_set = pm.sets(anim_type_sets, n=name)

    def _update_limb_anim_set(self, anim_type_sets):
        limb_anim_set = self.limb_anim_set
        LOGGER.info(f'limb_anim_set: {limb_anim_set}')
        if limb_anim_set is None:
            raise NoLimbAnimSetError(f'Expected a limb_anim_set, got: '
                                     f'{limb_anim_set}')
        pm.sets(limb_anim_set, addElement=anim_type_sets)

    def _create_or_update_limb_anim_set(
            self, anim_type_attributes=(AttributesEnum.FK_ANIMS,)):
        """
        Create or update an existing limbs animation controllers sets regrouping
        sets of animation controllers for each of given anim_type_attributes.
        :param anim_type_attributes: list of anim type names ('fk_anims',
        'ik_anims', etc...).
        :type anim_type_attributes: tuple, list
        """
        ind = Indent(0)
        anim_type_sets = self._create_anim_type_sets(anim_type_attributes)
        try:
            self._update_limb_anim_set(anim_type_sets)
        except (MissingPymelLimbAttributeError, NoLimbAnimSetError) as e:
            LOGGER.info(str(e))
            self._create_limb_anim_set(anim_type_sets)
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

    def _initialize_limb_system_grp(self):
        limb_system_grp_name = f'{self.label}_system_grp'
        try:
            LOGGER.info(f'self.system_grp: {self.system_grp}')
            if not self.system_grp:
                self.system_grp = self._create_group(
                    limb_system_grp_name, parent=self.global_system_grp,
                    name_override=limb_system_grp_name)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
            self.system_grp = self._create_group(limb_system_grp_name,
                                                 parent=self.global_system_grp)

    @abstractmethod
    def build(self):
        pass
