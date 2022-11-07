from ...pymonk_enum import PymonkEnum
from .base_limb import BaseLimb


class CenterLimb(BaseLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self.side = PymonkEnum.CENTER
        self.color = PymonkEnum.YELLOW


class SideLimb(BaseLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = PymonkEnum.LEFT
        self.color = PymonkEnum.BLUE
