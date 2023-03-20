from smks_core.rigging.pymonk.limb_settings.base_limbs.base_limb import BaseLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class BaseCenterLimb(BaseLimb):
    def __init__(self):
        super(BaseCenterLimb, self).__init__()
        self.side = PymonkEnum.CENTER
        # self.color = PymonkEnum.YELLOW

        self.offset = self.direction

