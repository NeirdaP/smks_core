from smks_core.rigging.pymonk.builders.guide_builders.guide_builder import (
    GuideBuilder)
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class HeadGuideBuilder(GuideBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_HEAD_CONTROLLER
