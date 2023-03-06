import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    TipGuideError, UpGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property, item_limb_property
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.utils.maya.axes import show_local_axes


class BaseGuideBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseGuideBuilder, self).__init__(pymel_limb, limb_settings)

    global_guides_grp = item_root_limb_property('guides_grp', None)
    guide_helpers_grp = item_root_limb_property('guide_helpers_grp', None)
    guide_joints_grp = item_root_limb_property('guide_joints_grp', None)

    base_guide = item_limb_property('base_guide', None)
    tip_guide = item_limb_property('tip_guide', None)
    up_guide = item_limb_property('up_guide', None)

    @property
    def guides(self):
        # return self.pymel_limb.get_guides()
        return self.pymel_limb.get_connected_elements(AttributesEnum.GUIDES)

    # @property
    # def base_guide(self):
    #     return self.guides[0]

    @property
    def split_guides(self):
        return self.guides[1:-2]

    # def up_guide(self):
    #     guides = self.guides
    #     if len(guides) < 2:
    #         return None
    #     up_guide = guides[-1]
    #     if not pm.objExists(up_guide.up):
    #         raise UpGuideError('Up guide {} has no up attribute'.format(
    #             up_guide))
    #     return up_guide
    #
    # @property
    # def tip_guide(self):
    #     try:
    #         tip_guide = self.guides[-2]
    #     except IndexError:
    #         return None
    #     if not pm.objExists(tip_guide.tip):
    #         raise TipGuideError(f'Tip guide {tip_guide} has no tip attribute')
    #     return tip_guide

    # @property
    # def up_guide(self):
    #     return self.pymel_limb.get_up_guide()

    @property
    def guide_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.GUIDE_JOINTS)

    def _create_guide_joints(self):
        raise NotImplementedError(
            'Please implement _create_guide_joints method.')

    def _create_guide_controllers(self):
        raise NotImplementedError(
            'Please implement _create_guide_controllers method.')

    def create(self):
        raise NotImplementedError('Please implement create method.')
