import pymel.core as pm

from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    _base_guide_builder import _BaseGuideBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.memories import (
    get_guide_memory)



class GuideBuilder(_BaseGuideBuilder):
    """Default GuideBuilder"""

    def _restore_guides_position(self):
        limb = self.limb
        guides = limb.guides
        splits = limb.split_guides
        split_joints = limb.split_guide_joints
        guides_memory = limb.guides_memory

        if not guides:
            return
        if len(guides) == 1:
            return
        if not splits:
            return
        if not split_joints:
            return
        splits_amount = len(splits)
        split_joints_amount = len(split_joints)
        if splits_amount != split_joints_amount:
            raise IndexError(f'Expected as many splits as split_joints, got '
                             f'{splits_amount} splits  and'
                             f' {split_joints_amount} split_joints.')
        splits_amount = len(splits) + 1


        for i, (split_guide, split_joint) in enumerate(zip(splits,
                                                           split_joints)):
            split_guide.radius.set(0.75)

            guide_memory = get_guide_memory(guides_memory, i)
            split_position = self._get_split_position(i, splits_amount,
                                                      guide_memory)
            pm.xform(split_guide, ws=True, t=split_position)
            if guide_memory:
                guide_memory_shape = guide_memory.getShape()
                split_joint.radius.set(guide_memory_shape.localScaleX.get())

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        LOGGER.info(f'Building : {self}')
        LOGGER.info(f'Building : {self} {self.limb}')
        LOGGER.info(f'{get_(1)}self.up: {self.up}')
        super().build()
        self._place_tip_and_up_guides()
        poly_plane = self._create_plane()
        for i, split_guide in enumerate(self.limb.split_guides):
            pm.geometryConstraint(poly_plane, split_guide)
        self._restore_guides_position()
        # self._check_distance_between_guides()
