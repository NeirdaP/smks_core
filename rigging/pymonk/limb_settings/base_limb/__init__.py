from ...pymonk_enum import PymonkEnum
from .base_limb import BaseLimb


class CenterLimb(BaseLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self.side = PymonkEnum.CENTER
        self.color = PymonkEnum.YELLOW

        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction


class SideLimb(BaseLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = PymonkEnum.LEFT
        self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
