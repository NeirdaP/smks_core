from smks_core.src.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.maya.builders.guide_builders.guide_builder import (
    GuideBuilder)


class EyesGuideBuilder(GuideBuilder):
    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_EYES_CONTROLLER

    @property
    def shape_direction(self):
        return 0, 0, 1
