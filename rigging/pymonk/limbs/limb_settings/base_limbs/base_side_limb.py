from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_limb import BaseLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class BaseSideLimb(BaseLimb):
    def __init__(self):
        super(BaseSideLimb, self).__init__()
        self.side = PymonkEnum.LEFT
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
