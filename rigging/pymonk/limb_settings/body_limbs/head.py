from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.\
    head_guide_builder import HeadGuideBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class Head(BaseCenterLimb):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -220]
        # self.color = 'green'
        self.fk_orient_switch = True
        self.auto_follow = False

    @property
    def color(self):
        return PymonkEnum.GREEN

    def get_guide_builder(self, pymel_limb):
        return HeadGuideBuilder(pymel_limb, self)
