from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Cog(BaseCenterLimb):
    def __init__(self):
        super(Cog, self).__init__()
        self.graph_offset = [0, -7.5]
        self.offset = (0, 49, 0)
        # self.color = 'green'
        self.length = 1

    @property
    def color(self):
        return PymonkEnum.GREEN
