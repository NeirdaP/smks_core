from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .abstract_guide_builder import \
    AbstractGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class AbstractModBuilder(AbstractGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractModBuilder, self).__init__(pymel_limb, limb_settings)

    global_msh_grp = item_root_limb_property('msh_grp', None)

    def build(self):
        pass

    def delete(self):
        pass
