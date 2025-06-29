from typing import List

from pymel.core.nodetypes import Transform, Joint

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.pymonk.core.exceptions.limb_models import (
    LimbModelMultiAttributeError)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_single_elements\
    import MayaLimbSingleElements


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

        guides = self.guides
        core_guides = (base_guide, tip_guide, up_guide)
        split_guides = [guide for guide in guides if guide not in core_guides]
        return split_guides

    @property
    def split_guide_names(self) -> List[str]:
        base_guide = self.base_guide_name
        tip_guide = self.tip_guide_name
        up_guide = self.up_guide_name

        guides = self.guide_names
        core_guides = (base_guide, tip_guide, up_guide)
        split_guides = [guide for guide in guides if guide not in core_guides]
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
        guides = [self.base_guide_name, self.tip_guide_name,
                  self.up_guide_name] + self.split_guide_names
        # Filter out None values
        return [guide for guide in guides if guide is not None]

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
        guide_joints = self.guide_joints
        core_guide_joints = (base_guide_joint,)
        split_guide_joints = [guide_joint for guide_joint in guide_joints if
                              guide_joint not in core_guide_joints]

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
        if not extended_skin_joints and self.rig_mode_is_connection:
            LOGGER.warning(f'{self} has no skin joints, listing '
                           f'remote_skin_joints instead...')
            extended_skin_joints = list(self.remote_skin_joints)
        tip_joint = self.tip_joint
        if tip_joint:
            extended_skin_joints.append(tip_joint)
        return extended_skin_joints

    @property
    def effective_skin_joints(self):
        """
        Returns:
            List of joints that are meant for skinning.
            Either skin_joints or remote_skin_joints

        Raises:
            RuntimeError: If both skin joints and remote skin joints exist.

        """
        skin_joints = self.skin_joints
        remote_skin_joints = self.remote_skin_joints
        if skin_joints and not remote_skin_joints:
            return skin_joints
        elif remote_skin_joints and not skin_joints:
            return remote_skin_joints

        print_list(skin_joints, 'skin_joints')
        print_list(remote_skin_joints, 'remote_skin_joints')
        raise RuntimeError('Expected either skin_joints or '
                           'remote_skin_joints, got both.')

    @property
    def effective_fk_joints(self):
        """
        Returns:
            List of joints that should be constrained by anim controllers.
            Either fk_joints, skin_joints or remote_skin_joints.
        """
        fk_joints = self.fk_joints
        skin_joints = self.skin_joints
        remote_skin_joints = self.remote_skin_joints

        if fk_joints:
            return fk_joints

        if skin_joints:
            return skin_joints

        if remote_skin_joints:
            rig_mode = self.rig_mode
            assert rig_mode == RigMode.CONNECTION, (
                f'Expected RigMode connection, got: {rig_mode}')
            return remote_skin_joints

        print_list(fk_joints, 'fk_joints')
        print_list(skin_joints, 'skin_joints')
        print_list(remote_skin_joints, 'remote_skin_joints')
        raise RuntimeError('Expected either fk_joints, skin_joints or '
                           'remote_skin_joints, got None.')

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
    def remote_skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(LimbAttribute.REMOTE_SKIN_JOINTS)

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

    @property
    def bend_anim_nulls(self):
        return self.elements.get_multi(LimbAttribute.BEND_ANIM_NULLS)

    @property
    def bend_extreme_anim_nulls(self):
        return self.elements.get_multi(LimbAttribute.BEND_EXTREME_ANIM_NULLS)

    @property
    def optional_mass_comp_nodes(self):
        return self.elements.get_multi(LimbAttribute.OPTIONAL_MASS_COMP_NODE)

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
