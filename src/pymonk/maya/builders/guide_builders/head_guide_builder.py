
from smks_core.src.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.maya.builders.guide_builders.guide_builder import \
    GuideBuilder


class HeadGuideBuilder(GuideBuilder):
    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_HEAD_CONTROLLER
