import pymel.core as pm

from smks_core.src.maya.nodes.xforms.local_rotation_axes import show_local_axes
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    _base_guide_builder import _BaseGuideBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.set import (
    lock_joint_xforms, reset_left_handed_joint)


class SimpleGuideBuilder(_BaseGuideBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        raise NotImplementedError('Please do not use this')

        self._guides = []

        self.tip = False
        self.up = False

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    # base_guide = item_limb_property(LimbAttribute.BASE_GUIDE, None)

    @property
    def root_guides(self):
        return self.root.guides

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError(f'Expected a single root_guide, got '
                             f'{len(root_guides)}')
        return root_guides[0]

    def _create_guide_joints(self):
        guides = self.limb.split_guides
        guides.insert(0, self.limb.base_guide)
        for i, guide in enumerate(guides):
            if i:
                parent = self.limb.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent,
                                             rotate_order=self.rotate_order)
            joint.radius.set(self.limb.model.radius.get())
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            if self.is_valid_left_handed:
                reset_left_handed_joint(joint)
            joint.t.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)
            # lock_joint_xforms(joint)  # use if Rotate is not needed.

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super().build()
        self._restore_guides_position()
        # self._check_distance_between_guides()
