import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.\
    simple_guide_builder import SimpleGuideBuilder

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class GuideBuilder(SimpleGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(GuideBuilder, self).__init__(pymel_limb, limb_settings)

    def _restore_guides_position(self):
        guides = self.guides
        if not self.guides:
            return
        if len(guides) == 1:
            return
        splits = self.split_guides
        if not splits:
            return
        split_joints = self.split_guide_joints
        if not split_joints:
            return
        LOGGER.info(f'split_joints: {split_joints} (type: '
                    f'{type(split_joints)})')

        splits_amount = len(splits)
        split_joints_amount = len(split_joints)
        if splits_amount != split_joints_amount:
            raise IndexError(f'Expected as many splits as split_joints, got '
                             f'{splits_amount} splits  and'
                             f' {split_joints_amount} split_joints.')
        splits_amount = len(splits) + 1
        try:
            guides_memory = self.guides_memory
        except AttributeError as e:
            LOGGER.warning(str(e))
            guides_memory = []

        LOGGER.info('Restoring guide position and guide_joint radius...')
        for i, (split_guide, split_joint) in enumerate(
                zip(splits, split_joints)):
            split_guide.radius.set(0.75)

            guide_memory = self._get_guide_memory(guides_memory, i)
            split_position = self._get_split_position(i, splits_amount,
                                                      guide_memory)

            pm.xform(split_guide, ws=True, t=split_position)
            if guide_memory:
                guide_memory_shape = guide_memory.getShape()
                LOGGER.info(f'Restoring split_joint {split_joint} radius from '
                            f'guide_memory shape {guide_memory_shape}.')
                split_joint.radius.set(guide_memory_shape.localScaleX.get())

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super(GuideBuilder, self).build()
        self._place_tip_and_up_guides()
        if self.limb_type == PymonkEnum.SOLE:
            poly_plane = self._create_plane(vertices=4)
        else:
            poly_plane = self._create_plane()
        for i, split_guide in enumerate(self.split_guides):
            pm.geometryConstraint(poly_plane, split_guide)
        self._restore_guides_position()
        # self._check_distance_between_guides()
