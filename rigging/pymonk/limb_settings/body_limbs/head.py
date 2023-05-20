from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class Head(BaseCenterLimb):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -220]
        # self.color = 'green'
        self.orient_switch = True
        self.auto_follow = False

    @property
    def color(self):
        return PymonkEnum.GREEN
