from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class Cog(BaseCenterLimb):
    def __init__(self):
        super(Cog, self).__init__()
        self.graph_offset = [0, -200]
        self.offset = (0, -50, 0)
        # self.color = 'green'
        self.length = 1

    @property
    def color(self):
        return PymonkEnum.GREEN
