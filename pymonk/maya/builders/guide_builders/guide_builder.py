import pymel.core as pm

from smks_core.pymonk.maya.builders.guide_builders._base_guide_builder import (
    _BaseGuideBuilder)


class GuideBuilder(_BaseGuideBuilder):

    def _restore_guides_position(self):
        elements = self.limb.elements
        guides = elements.guides
        splits = elements.split_guides
        split_joints = elements.split_guide_joints
        guides_memory = elements.guides_memory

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

            guide_memory = self._get_guide_memory(guides_memory, i)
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
        super().build()
        self._place_tip_and_up_guides()
        poly_plane = self._create_plane()
        for i, split_guide in enumerate(self.limb.elements.split_guides):
            pm.geometryConstraint(poly_plane, split_guide)
        self._restore_guides_position()
        # self._check_distance_between_guides()
