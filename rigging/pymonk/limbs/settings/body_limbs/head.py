from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.rigging.pymonk.builders.guide_builders.head_guide_builder import HeadGuideBuilder
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Head(CenterLimbSettings):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -8]
        # self.color = 'green'
        self.fk_orient_switch = True
        self.auto_follow = False

    @property
    def color(self):
        return PymonkEnum.GREEN

    def get_guide_builder(self, pymel_limb):
        return HeadGuideBuilder(pymel_limb, self)
