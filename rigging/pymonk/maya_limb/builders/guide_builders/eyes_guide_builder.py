from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder \
    import GuideBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class EyesGuideBuilder(GuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyesGuideBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_EYES_CONTROLLER

    @property
    def shape_direction(self):
        return 0, 0, 1
