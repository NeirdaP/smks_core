from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.rigging.pymonk.builders.abstract_builder import AbstractBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.pymonk_exceptions import (
    MissingPymelLimbAttributeError, NoLimbAnimSetError)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_root_limb_property, item_limb_property
from smks_core.utils.maya.node_types import NodeTypes


class _AbstractRigBuilder(AbstractBuilder):


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES = {Ae.SKIN_JOINTS,
                                   Ae.FK_JOINTS,
                                   Ae.FK_ANIMS,
                                   Ae.FK_ANIM_NULLS,
                                   Ae.SYSTEM_NODES,
                                   Ae.ANIM_SETS,
                                   Ae.FK,
                                   Ae.IK}

    all_anim_set = item_root_limb_property(Ae.ALL_ANIM_SET, None)
    limb_anim_set = item_limb_property(Ae.LIMB_ANIM_SET, None)
    system_grp = item_limb_property(Ae.SYSTEM_GRP, None)

    @property
    def controller_sets(self):
        return self.get_elements(Ae.ANIM_SETS)

    @property
    def children_anim_anchor(self):
        return self.get_element(Ae.CHILDREN_ANIMS_ANCHOR)

    @property
    def skin_joints(self):
        return self.get_elements(Ae.SKIN_JOINTS)

    @property
    def extended_skin_joints(self):
        """
        Return an extended list of skin_joints with tip_joint (if
        any) as
        last element of the list even though it's not a skin_joint
        strictly
        speaking.
        :return: (self.skin_joints + self.tip_joint)
        :rtype: list
        """
        LOGGER.debug(f'Getting limbs {self}\'s extended_skin_joints...')
        extended_skin_joints = list(self.skin_joints)
        tip_joint = self.tip_joint
        if tip_joint:
            extended_skin_joints.append(tip_joint)
        LOGGER.debug(f'{self} extended_skin_joints: {extended_skin_joints}')
        return extended_skin_joints

    def _initialize_attribute(self, attribute_model):
        """
        Check if queried attribute exists or add it.
        :param attribute_model:
        :return:
        """
        try:
            attr = self.get_attribute(attribute_model)
            LOGGER.info(f'attr {attr} already exists. Returning it.')
            return attr
        except MissingPymelLimbAttributeError:
            LOGGER.info(f'attr {attribute_model} does not exist. Adding it.')
            return self.add_attribute(attribute_model)

    def _get_best_skin_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        parent = self.parent
        if not parent:
            return self.global_skin_grp

        parent_extended_skin_joints = parent.extended_skin_joints
        if parent_extended_skin_joints:
            return parent_extended_skin_joints[-1]

        parent_skin_joints = parent.skin_joints
        if parent_skin_joints:
            return parent_skin_joints[-1]

        return self.global_skin_grp


    def _get_best_fk_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        parent = self.parent
        if not parent:
            return self.global_skin_grp

        if parent.fk_joints:
            return parent.fk_joints[-1]

        return self._get_best_skin_joint_parent()

    def _set_anim_display_mode(self):
        visible = (self.global_anim_grp, self.global_msh_grp)
        for grp in visible:
            grp.v.set(True)
        hidden = (self.global_system_grp, )
        for grp in hidden:
            grp.v.set(False)

    def _create_anim_type_sets(self, anim_type_attributes):
        """
        Return a list of sets, created from a list of given anim_controller
        types such as fk_anim, ik_anim, etc...
        :return: list of anim controllers sets (one for
        each anim_type_attribute)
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
        name = self._get_name(NodeTypes.SET, 'anim')
        self.limb_anim_set = pm.sets(anim_type_sets, n=name)

    def _update_limb_anim_set(self, anim_type_sets):
        """
        Updates the limb animation set by adding elements from the given
        animation type sets.

        Parameters:
        - anim_type_sets (list or set): A collection of animation type sets to
        add to the limb animation set.

        Returns:
        - None

        Raises:
        - NoLimbAnimSetError: If the limb animation set is not initialized
        before calling this method.

        Note:
        - If the limb animation set is not initialized (i.e., is None), a
        NoLimbAnimSetError is raised.
        - The method adds elements from the provided animation type sets to the
        limb animation set.
        """
        limb_anim_set = self.limb_anim_set
        LOGGER.info(f'limb_anim_set: {limb_anim_set}')
        if limb_anim_set is None:
            raise NoLimbAnimSetError(f'Expected a limb_anim_set, got: '
                                     f'{limb_anim_set}')
        pm.sets(limb_anim_set, addElement=anim_type_sets)

    def _create_or_update_limb_anim_set(self,
                                        anim_type_attributes=(Ae.FK_ANIMS,)):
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
        """
        Initializes the limb system group for the current instance.

        This method checks if the `system_grp` attribute is already set. If not,
        it creates a new group with a name derived from the instance label,
        and associates it with the global system group.

        Parameters:
        - None

        Returns:
        - None

        Raises:
        - MissingPymelLimbAttributeError: If there is an issue with Pymel limb
        attributes.

        Note:
        - If the `system_grp` attribute is already set, no action is taken.
        - If a `MissingPymelLimbAttributeError` is caught, a warning is logged,
          and a new system group is created without specifying a parent.
        """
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

    @property
    def best_fk_anim_parent(self) -> pm.nt.Transform:
        """
        :return: children_anim_anchor null if any, or the last fk controller.
        :rtype: pm.nt.Transform
        """
        children_anim_anchor = self.children_anim_anchor
        if children_anim_anchor:
            return children_anim_anchor
        return self.fk_anims[-1]

    def set_animation_mode(self):
        self.hide_items((self.global_limbs_grp, self.guides_grp,
                         self.system_grp))
        self.show_item(self.global_anim_grp)

    @abstractmethod
    def build(self):
        pass
