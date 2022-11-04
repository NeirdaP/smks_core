from ...pymonk_enum import PymonkEnum
from .base_limb import BaseLimb


class CenterLimb(BaseLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self._side = PymonkEnum.CENTER
        self._color = PymonkEnum.YELLOW


class SideLimb(BaseLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self._side = PymonkEnum.LEFT
        self._color = PymonkEnum.BLUE
