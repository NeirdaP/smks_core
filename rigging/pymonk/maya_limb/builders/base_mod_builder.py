from smks_core.rigging.pymonk.maya_limb.builders.base_guide_builder import \
    BaseGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class BaseModBuilder(BaseGuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(BaseModBuilder, self).__init__(pymel_limb, limb_settings)

    global_msh_grp = item_root_limb_property('msh_grp', None)

    def create(self):
        raise NotImplementedError('Please implement create method.')
