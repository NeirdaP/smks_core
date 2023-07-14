from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Pelvis(CenterLimbSettings):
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
