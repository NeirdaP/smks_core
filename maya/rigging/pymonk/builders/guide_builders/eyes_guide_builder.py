from smks_core.maya.rigging.pymonk.builders.guide_builders.guide_builder import (
    GuideBuilder)
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class EyesGuideBuilder(GuideBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_EYES_CONTROLLER

    @property
    def shape_direction(self):
        return 0, 0, 1
