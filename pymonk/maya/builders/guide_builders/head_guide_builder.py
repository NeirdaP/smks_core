from smks_core.pymonk.maya.builders.guide_builders.guide_builder import (
    GuideBuilder)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class HeadGuideBuilder(GuideBuilder):
    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_HEAD_CONTROLLER
