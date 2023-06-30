from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Pelvis(BaseCenterLimb):
    def __init__(self):
        super(Pelvis, self).__init__()
        self.graph_offset = [0, 1.5]
        self.offset = (0, -1, 0)
        # self.color = 'green'
        self.direction = (0, -1, 0)
        self.length = 0
        self.auto_follow = False

    @property
    def color(self):
        return PymonkEnum.YELLOW
