from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder \
    import GuideBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class HeadGuideBuilder(GuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(HeadGuideBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_HEAD_CONTROLLER
