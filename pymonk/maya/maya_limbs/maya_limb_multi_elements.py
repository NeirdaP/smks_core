from collections import OrderedDict
from typing import List

from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.nodes.xforms.pymel import get_world_matrix
from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         NoGuidesError)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limbs.maya_limb_single_elements import (
    MayaLimbSingleElements)
from smks_core.pymonk.maya.guide_tools import (restore_guides_placement,
                                               restore_guide_joints_radius)


class MayaLimbMultiElements(MayaLimbSingleElements):

    @property
    def follower_models(self) -> List[MayaLimbModel]:
        try:
            return  self.elements.get_multi(LimbAttribute.FOLLOWERS)
        except LimbModelMultiAttributeError:
            return []

    @property
    def follower_names(self) -> List[str]:
        return self.elements.get_multi_names(LimbAttribute.FOLLOWERS)

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def guides(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.GUIDES)

    @property
    def guide_names(self) -> List[str]:
        return self.elements.get_multi_names(LimbAttribute.GUIDES)

    @property
    def split_guides(self) -> List[Transform]:
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        LOGGER.info(f'base_guide: {base_guide}')
        LOGGER.info(f'tip_guide: {tip_guide}')
        LOGGER.info(f'up_guide: {up_guide}')

        guides = self.guides
        LOGGER.info(f'guides: {guides}')
        core_guides = (base_guide, tip_guide, up_guide)
        LOGGER.info(f'core_guides: {core_guides}')
        split_guides = [guide for guide in guides if guide not in core_guides]
        LOGGER.info(f'split_guides: {split_guides}')
        return split_guides

    @property
    def split_guide_names(self) -> List[str]:
        base_guide = self.base_guide_name
        tip_guide = self.tip_guide_name
        up_guide = self.up_guide_name
        LOGGER.info(f'base_guide: {base_guide}')
        LOGGER.info(f'tip_guide: {tip_guide}')
        LOGGER.info(f'up_guide: {up_guide}')

        guides = self.guide_names
        LOGGER.info(f'guides: {guides}')
        core_guides = (base_guide, tip_guide, up_guide)
        LOGGER.info(f'core_guides: {core_guides}')
        split_guides = [guide for guide in guides if guide not in core_guides]
        LOGGER.info(f'split_guides: {split_guides}')
        return split_guides

    def get_guides_for_placement(self) -> List[Transform]:
        """
        Returns:
            Guides in a specific order for placement accuracy (base needs to
            be placed first, then tip, then up, so that split guide can
            finally be placed on the proper plane).
        """
        return ([self.base_guide, self.tip_guide, self.up_guide] +
                self.split_guides)

    @property
    def guide_names_for_placement(self) -> List[str]:
        """
        Returns:
            Guides in a specific order for placement accuracy (base needs to
            be placed first, then tip, then up, so that split guide can
            finally be placed on the proper plane).
        """
        return ([self.base_guide_name, self.tip_guide_name,
                 self.up_guide_name] + self.split_guide_names)

    def get_guides_matrices(self, recursive: bool=None):
        """
        Retrieve a dictionary containing world matrices or joint radii for
        guides and guide joints.

        Args:
            recursive: Set to True to get elements recursively. Default: None.

        Returns:
            OrderedDict: A dictionary where keys are guide or guide_joint names
                         , and values are corresponding world matrices or joint
                         radii.

        Example:
            The method can be called like this:
            result = instance_of_class.get_guides_matrix(recursive=True)
            print(result)
            {'guide1': matrix1, 'guide2': matrix2, 'joint1': radius1, 'joint2':
            radius2}
        """
        matrices_dict = OrderedDict()
        if self.guides:
            for guide in self.guide_names_for_placement:
                matrices_dict[guide] = get_world_matrix(guide)
            for guide_joint in self.guide_joint_names:
                matrices_dict[guide_joint] = get_joint_radius(guide_joint)
            # TODO - Add followers connections ? (generally lost when
            #  rebuilding guides)

        if recursive:
            for child in self.children:
                matrices_dict.update(child.get_guides_matrices(recursive))
        return matrices_dict

    def set_guides_matrices(self, matrix_dict: OrderedDict,
                            recursive: bool=None):
        """
        Set the placement matrices and joint radii for guides and guide joints
        based on the provided dictionary.

        Args:
            matrix_dict (dict or OrderedDict): A dictionary where keys are
            guide or guide_joint names,
                                               and values are corresponding
                                               world matrices or joint radii.
            recursive (bool, optional): If True, apply matrices to child
            elements recursively.
                                         Defaults to False.

        Raises:
            TypeError: If matrix_dict is not a dictionary or an ordered
            dictionary.

        Example:
            The method can be called like this:
            matrix_data = {'guide1': matrix1, 'guide2': matrix2,
            'joint1': radius1, 'joint2': radius2}
            instance_of_class.set_guides_matrix(matrix_data, recursive=True)
        """
        if not isinstance(matrix_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected a matrix_dict of type'
                            f' {(dict, OrderedDict)}, got {type(matrix_dict)}')
        if not self.guides:
            raise NoGuidesError(f'{self} has no guides.')
        restore_guides_placement(self.guide_names_for_placement, matrix_dict)
        restore_guide_joints_radius(self.guide_joint_names, matrix_dict)
        if recursive:
            for child in self.children:
                child.set_guides_matrices(matrix_dict, recursive=recursive)

    @property
    def guide_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.GUIDE_JOINTS)

    @property
    def guide_joint_names(self) -> List[str]:
        """cmds friendly"""
        return self.elements.get_multi_names(LimbAttribute.GUIDE_JOINTS)

    @property
    def split_guide_joints(self) -> List[Joint]:
        # return [guide_joint for guide_joint in self.guide_joints
        #         if guide_joint not in (self.base_guide_joint,)]

        base_guide_joint = self.base_guide_joint
        LOGGER.info(f'base_guide_joint: {base_guide_joint}')

        guide_joints = self.guide_joints
        LOGGER.info(f'guide_joints: {guide_joints}')

        core_guide_joints = (base_guide_joint,)
        LOGGER.info(f'core_guide_joints: {core_guide_joints}')

        split_guide_joints = [guide_joint for guide_joint in guide_joints if
                              guide_joint not in core_guide_joints]
        LOGGER.info(f'split_guide_joints: {split_guide_joints}')

        return split_guide_joints

    @property
    def guides_memory(self):
        return self.elements.get_multi(LimbAttribute.GUIDES_MEMORY)

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def fk_anims(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.FK_ANIMS)

    @property
    def ik_anims(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.IK_ANIMS)

    @property
    def bend_anims(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.MICRO_ANIMS)

    @property
    def anims(self) -> List[Transform]:
        anims = []
        for anim_group in (
        self.fk_anims, self.ik_anims, self.bend_anims, self.bend_extreme_anims,
        self.micro_anims):
            if anim_group:
                anims += anim_group
        return anims

    @property
    def leader_anims(self) -> List[Transform]:
        bend_extreme_anims = self.bend_extreme_anims
        bend_anims = self.bend_anims
        if not bend_extreme_anims and not bend_anims:
            return []
        leader_anims = list(bend_anims)
        extreme_amount = len(bend_extreme_anims)
        assert extreme_amount == 2, (
            f'Expected 2 extreme bend anims, got {extreme_amount}: '
            f'{bend_extreme_anims}.')
        leader_anims.insert(0, bend_extreme_anims[0])
        leader_anims.append(bend_extreme_anims[-1])
        return leader_anims

    @property
    def extended_skin_joints(self) -> List[Joint]:
        """
        Return an extended list of skin_joints with tip_joint (if
        any) as
        last element of the list even though it's not a skin_joint
        strictly
        speaking.
        Returns:
            (self.skin_joints + self.tip_joint)
        """
        extended_skin_joints = list(self.skin_joints)
        tip_joint = self.tip_joint
        if tip_joint:
            extended_skin_joints.append(tip_joint)
        return extended_skin_joints

    @property
    def mid_skin_joint(self) -> Joint:
        return self.skin_joints[-1]

    @property
    def ik_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.IK_JOINTS)

    @property
    def ik_handles(self):
        return self.elements.get_multi(LimbAttribute.IK_HANDLES)

    @property
    def ik_handle(self):
        return self.elements.get_multi(LimbAttribute.IK_HANDLES)[0]

    @property
    def skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.SKIN_JOINTS)

    @property
    def leader_skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.LEADER_SKIN_JOINTS)


    @property
    def follower_skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.FOLLOWER_SKIN_JOINTS)


    @property
    def blend_skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.BLEND_SKIN_JOINTS)

    @property
    def fk_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.FK_JOINTS)

    @property
    def fk_chain_connected_anim_nulls(self) -> List[Transform]:
        return self.elements.get_multi(
                LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS)

    @property
    def fk_anim_nulls(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.FK_ANIM_NULLS)

    @property
    def fk_chain_connected_skin_nulls(self) -> List[Transform]:
        return self.elements.get_multi(
                LimbAttribute.FK_CHAIN_CONNECTED_SKIN_NULLS)

    @property
    def bend_system_grps(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.BEND_SYSTEM_GROUPS)

    @property
    def connected_nulls(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.CONNECTED_NULLS)

    #  __        __   __  ___  __       ___  __
    # /__` |__| /  \ |__)  |  /  ` |  |  |  /__`
    # .__/ |  | \__/ |  \  |  \__, \__/  |  .__/
    @property
    def base_guide_joint(self) -> Joint:
        return self.guide_joints[0]

    @property
    def last_guide_joint(self) -> Joint:
        return self.guide_joints[-1]

    @property
    def base_skin_joint(self) -> Joint:
        return self.skin_joints[0]
