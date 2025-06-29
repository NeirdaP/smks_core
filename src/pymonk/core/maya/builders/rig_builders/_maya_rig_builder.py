from typing import List

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import ObjectSet

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute

from smks_core.src.pymonk.core.maya.builders.maya_builder import MayaBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.exceptions.builders import NoLimbAnimSetError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_children_limbs


class _MayaRigBuilder(MayaBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements = {LimbAttribute.SKIN_JOINTS,
                                 LimbAttribute.FK_JOINTS,
                                 LimbAttribute.FK_ANIMS,
                                 LimbAttribute.FK_ANIM_NULLS,
                                 LimbAttribute.SYSTEM_NODES,
                                 LimbAttribute.ANIM_SETS,
                                 LimbAttribute.FK,
                                 LimbAttribute.IK}
        self._skin_grp = None
        self._remote_skin_grp = None
        self._blend_skin_grp = None
        self._global_system_grp = None
        self._anim_grp = None

    # region Properties
    @property
    def skin_grp(self):
        if self._skin_grp is None:
            self._skin_grp = self.root.skin_grp
        return self._skin_grp

    @property
    def remote_skin_grp(self):
        if self._remote_skin_grp is None:
            self._remote_skin_grp = self.root.remote_skin_grp
        return self._remote_skin_grp

    def blend_skin_grp(self):
        if self._blend_skin_grp is None:
            self._blend_skin_grp = self.root.blend_skin_grp
        return self._blend_skin_grp

    @property
    def global_system_grp(self):
        if self._global_system_grp is None:
            self._global_system_grp = self.root.system_grp
        return self._global_system_grp

    @property
    def anim_grp(self):
        if self._anim_grp is None:
            self._anim_grp = self.root.anim_grp
        return self._anim_grp

    @property
    def children(self):
        return get_children_limbs(self.limb)

    @property
    def controller_sets(self):
        return self.limb.elements.get_multi(LimbAttribute.ANIM_SETS)

    @property
    def limb_anim_set(self):
        return self.limb.limb_anim_set
    # endregion

    # region Private Methods
    def _initialize_attribute(self, attribute_model: CustomAttribute):
        """
        Check if queried attribute exists or add it.
        Args:
            attribute_model:
        """
        try:
            attr = self.limb.attribute.get(attribute_model)
            return attr
        except MissingLimbModelAttributeError:
            return self.limb.attribute.add(attribute_model)

    # def _get_best_skin_joint_parent(self):
    #     """
    #     Returns:
    #         best suitable joint parent from parent_pymel_limb.
    #     """
    #     LOGGER.info('Getting best skin joint parent...')
    #     LOGGER.info(f'self.limb: {self.limb}')
    #     parent_limb = self.parent
    #     if not parent_limb:
    #         LOGGER.info('No parent, returning skin_grp')
    #         return self.skin_grp
    #
    #     fix_skin = parent_limb.fix_skin
    #
    #     parent_extended_skin_joints = parent_limb.extended_skin_joints
    #     parent_skin_joints = parent_limb.skin_joints
    #
    #     parent = None
    #     if parent_extended_skin_joints:
    #         last_extended_skin_joint = parent_extended_skin_joints[-1]
    #         LOGGER.info('Using last extended skin joint (tip joint)')
    #         parent = last_extended_skin_joint
    #
    #     if parent_skin_joints:
    #         LOGGER.info('Using last parent skin joint')
    #         parent = parent_skin_joints[-1]
    #
    #     if parent and fix_skin and str(parent) == str(fix_skin):
    #         if self.limb.rig_mode == 1:
    #             LOGGER.info(f'Returning parent: {parent}')
    #             return parent
    #         else:
    #             LOGGER.info(f'parent is {fix_skin} and will be ignored.')
    #     else:
    #         LOGGER.info(f'Returning parent: {parent}')
    #         return parent
    #
    #     LOGGER.info(f'returning skin_grp: {self.skin_grp}')
    #     return self.skin_grp

    def _get_best_skin_joint_parent(self):
        """
        Returns:
            best suitable joint parent from parent_pymel_limb.
        """
        parent = self.parent
        skin_grp = self.skin_grp
        if not parent:
            return skin_grp

        parent_extended_skin_joints = parent.extended_skin_joints
        if parent_extended_skin_joints:
            print_list(parent_extended_skin_joints,
                       'parent_extended_skin_joints')
            return parent_extended_skin_joints[-1]

        parent_skin_joints = parent.skin_joints
        if parent_skin_joints:
            print_list(parent_skin_joints,'parent_skin_joints')
            return parent_skin_joints[-1]

        return skin_grp

    def _get_best_remote_skin_joint_parent(self):
        parent = self.parent
        remote_skin_grp = self.remote_skin_grp
        if not parent:
            return remote_skin_grp

        parent_remote_skin_joints = parent.remote_skin_joints
        if parent_remote_skin_joints:
            return parent_remote_skin_joints[-1]

        return remote_skin_grp

    def _get_best_fk_joint_parent(self):
        """
        Returns:
            Best suitable joint parent from parent_pymel_limb.
        """
        parent = self.parent
        if not parent:
            return self.skin_grp

        if parent.fk_joints:
            return parent.fk_joints[-1]

        return self._get_best_skin_joint_parent()

    def _create_anim_type_sets(self, anim_type_attributes) -> List[ObjectSet]:
        """
        Args:
            anim_type_attributes:

        Returns:
            list of sets, created from a list of given anim_controller rigging
            such as fk_anim, ik_anim, etc... (one for each anim_type_attribute)
        """
        anim_type_sets = []
        for anim_type_attribute in anim_type_attributes:
            try:
                anim_type_set = self._create_anim_type_set(anim_type_attribute)
                anim_type_sets.append(anim_type_set)
            except MissingLimbModelAttributeError as e:
                LOGGER.info(str(e))
        return anim_type_sets

    def _create_limb_anim_set(self,
                              anim_type_sets: List[ObjectSet]) -> ObjectSet:
        """
        Create a set for the entire limbs, including all sets in
        anim_type_sets.
        Args:
            anim_type_sets:

        Returns:

        """
        for anim_type_set in anim_type_sets:
            if not isinstance(anim_type_set, pm.nt.ObjectSet):
                raise TypeError(f'Expected an ObjectSet, got: '
                                f'{type(anim_type_set)}')
        name = self.get_name(MayaDgType.SET, extra_part='anim')
        anim_set = pm.sets(anim_type_sets, n=name)
        self.connect_single(anim_set, LimbAttribute.LIMB_ANIM_SET)
        return anim_set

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
        if limb_anim_set is None:
            raise NoLimbAnimSetError(f'Expected a limb_anim_set, got: '
                                     f'{limb_anim_set}')
        pm.sets(limb_anim_set, addElement=anim_type_sets)

    def _create_or_update_limb_anim_set(
            self, anim_type_attributes=(LimbAttribute.FK_ANIMS,)):
        """
        Create or update an existing limbs animation controllers sets
        regrouping sets of animation controllers for each of given
        anim_type_attributes.
        Args:
            anim_type_attributes: list of anim type names ('fk_anims',
            'ik_anims', etc...).
        """
        anim_type_sets = self._create_anim_type_sets(anim_type_attributes)
        try:
            self._update_limb_anim_set(anim_type_sets)
        except (MissingLimbModelAttributeError, NoLimbAnimSetError) as e:
            LOGGER.info(str(e))
            self._create_limb_anim_set(anim_type_sets)
        finally:
            pm.sets(self.root.all_anim_set, addElement=self.limb_anim_set)

    def _get_reversed_attr(self, attr_to_reverse: Attribute) -> Attribute:
        """
        Args:
            attr_to_reverse: numeric attribute which value you wish to value
            reversed.

        Returns:
            new node output attribute which value is equal to:
            1 - attr_to_reverse
        """
        reverse = self._create_node(MayaDgType.REVERSE,
                                    extra_part=f'{attr_to_reverse}_negate')
        pm.connectAttr(attr_to_reverse, reverse.inputX)
        return reverse.outputX
    # endregion
