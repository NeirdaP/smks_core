import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.rigging.pymonk.builders.guide_builders._base_guide_builder \
    import _BaseGuideBuilder


class GuideBuilder(_BaseGuideBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _restore_guides_position(self):
        LOGGER.info(f'Restoring {self} guides position')
        guides = self.guides
        LOGGER.info(f'guides: {guides}')
        if not guides:
            LOGGER.info(f'No guides, returning.')
            return
        if len(guides) == 1:
            LOGGER.info(f'len(guides) == 1, returning.')
            return
        splits = self.split_guides
        LOGGER.info(f'splits: {splits}')
        if not splits:
            LOGGER.info(f'No splits, returning.')
            return
        split_joints = self.split_guide_joints
        LOGGER.info(f'split_joints: {split_joints}')
        if not split_joints:
            LOGGER.info(f'No split_joints, returning.')
            return
        splits_amount = len(splits)
        LOGGER.info(f'splits_amount: {splits_amount}')
        split_joints_amount = len(split_joints)
        if splits_amount != split_joints_amount:
            raise IndexError(f'Expected as many splits as split_joints, got '
                             f'{splits_amount} splits  and'
                             f' {split_joints_amount} split_joints.')
        splits_amount = len(splits) + 1
        guides_memory = self.guides_memory


        LOGGER.info(f'split_joints: {split_joints}')
        for i, (split_guide, split_joint) in enumerate(zip(splits,
                                                           split_joints)):
            split_guide.radius.set(0.75)

            guide_memory = self._get_guide_memory(guides_memory, i)
            split_position = self._get_split_position(i, splits_amount,
                                                      guide_memory)
            LOGGER.info(f'split_guide: {split_guide}')
            LOGGER.info(f'split_position: {split_position}')
            pm.xform(split_guide, ws=True, t=split_position)
            if guide_memory:
                guide_memory_shape = guide_memory.getShape()
                LOGGER.debug(f'Restoring split_joint {split_joint} radius from '
                             f'guide_memory shape {guide_memory_shape}.')
                split_joint.radius.set(guide_memory_shape.localScaleX.get())

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super().build()
        self._place_tip_and_up_guides()
        poly_plane = self._create_plane()
        LOGGER.info(f'{self} self.split_guides: {self.split_guides}')
        for i, split_guide in enumerate(self.split_guides):
            pm.geometryConstraint(poly_plane, split_guide)
        LOGGER.info('Running restore guides position')
        self._restore_guides_position()
        # self._check_distance_between_guides()
