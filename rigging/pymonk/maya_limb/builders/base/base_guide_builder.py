import pymel.core as pm

from smks_core.rigging.pymonk.maya_limb.builders.base.base_builder import \
    BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class BaseGuideBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseGuideBuilder, self).__init__(pymel_limb, limb_settings)

    guides_root_grp = item_root_limb_property('guides_root_grp', None)
    guides_grp = item_root_limb_property('guides_grp', None)
    guide_helpers_grp = item_root_limb_property('guide_helpers_grp', None)
    guide_joints_grp = item_root_limb_property('guide_joints_grp', None)

    @property
    def guides(self):
        return self.pymel_limb.get_guides()

    @property
    def base_guide(self):
        return self.pymel_limb.get_base_guide()

    @property
    def split_guides(self):
        return self.pymel_limb.get_split_guides()

    @property
    def tip_guide(self):
        return self.pymel_limb.get_tip_guide()

    @property
    def up_guide(self):
        return self.pymel_limb.get_up_guide()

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

    @staticmethod
    def set_maya_to_guide_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsSurface=True)
