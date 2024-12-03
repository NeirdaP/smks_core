import pymel.core as pm

from smks_core.pymonk.maya.maya_limb_models.limb_model_properties import item_limb_property

from smks_core.maya.nodes.xforms.local_rotation_axes import show_local_axes

from smks_core.pymonk.maya.attribute_registry import (
    AttributeRegistry)
from smks_core.pymonk.maya.builders.guide_builders._base_guide_builder import _BaseGuideBuilder


class SimpleGuideBuilder(_BaseGuideBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.naming.name_args = {'core_name': self.limb.unique_label,
                                      'side': self.limb.attribute.side}
        self._guides = []

        self.tip = False
        self.up = False

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    base_guide = item_limb_property(AttributeRegistry.BASE_GUIDE, None)

    @property
    def root_guides(self):
        return self.root.get_guides()

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError(f'Expected a single root_guide, got '
                             f'{len(root_guides)}')
        return root_guides[0]

    def _create_guide_joints(self):
        guides = self.split_guides
        guides.insert(0, self.base_guide)
        for i, guide in enumerate(guides):
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent)
            joint.radius.set(self.pymel_limb.radius.get())
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            joint.t.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super().build()
        self._restore_guides_position()
        # self._check_distance_between_guides()
