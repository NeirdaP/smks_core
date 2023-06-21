import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property

from smks_core.utils.maya.axes import show_local_axes

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .base_guide_builder import BaseGuideBuilder


class SimpleGuideBuilder(BaseGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(SimpleGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args = {'core_name': self.limb_name, 'side': self.side_name}
        self.naming_args = dict(self.name_args)
        self.naming_args['naming_convention'] = self.naming_convention
        self._guides = []

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    base_guide = item_limb_property(AttributesEnum.BASE_GUIDE, None)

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

    @property
    def guide_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.GUIDE_JOINTS)

    @property
    def radius(self):
        return self.pymel_limb.radius.get()

    @property
    def parent_radius(self):
        return self.parent_pymel_limb.radius.get()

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
        super(SimpleGuideBuilder, self).build()
        self._restore_guides_position()
        # self._check_distance_between_guides()

    def delete(self):
        pass
