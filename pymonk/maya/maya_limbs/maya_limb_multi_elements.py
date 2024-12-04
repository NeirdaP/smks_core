from typing import List

from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.pymonk.maya.maya_limbs.maya_limb_single_elements import (
    MayaLimbSingleElements)


class MayaLimbMultiElements(MayaLimbSingleElements):

    @property
    def follower_models(self) -> List[MayaLimbModel]:
        try:
            return  self.elements.get_multi(AttributeRegistry.FOLLOWERS)
        except LimbModelMultiAttributeError:
            return []

    @property
    def follower_names(self) -> List[str]:
        return self.elements.get_multi_names(AttributeRegistry.FOLLOWERS)

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def guides(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.GUIDES)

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
    def guide_joints(self) -> List[Joint]:
        return self.elements.get_multi(AttributeRegistry.GUIDE_JOINTS)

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
        return self.elements.get_multi(AttributeRegistry.GUIDES_MEMORY)

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def fk_anims(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.FK_ANIMS)

    @property
    def ik_anims(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.IK_ANIMS)

    @property
    def bend_anims(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.BEND_ANIMS)

    @property
    def bend_extreme_anims(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.BEND_EXTREME_ANIMS)

    @property
    def micro_anims(self) -> List[Transform]:
        return self.elements.get_multi(AttributeRegistry.MICRO_ANIMS)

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
        # return self.get_elements(AttributeRegistry.LEADER_ANIMS)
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
    def ik_joints(self) -> List[Joint]:
        return self.elements.get_multi(AttributeRegistry.IK_JOINTS)

    @property
    def ik_handles(self):
        return self.elements.get_multi(AttributeRegistry.IK_HANDLES)

    @property
    def ik_handle(self):
        return self.elements.get_multi(AttributeRegistry.IK_HANDLES)[0]

    @property
    def skin_joints(self) -> List[Joint]:
        return self.elements.get_multi(AttributeRegistry.SKIN_JOINTS)

    @property
    def fk_joints(self) -> List[Joint]:
        return self.elements.get_multi(AttributeRegistry.FK_JOINTS)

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
