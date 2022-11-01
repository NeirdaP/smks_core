from .base_limb import BaseLimb


class CenterLimb(BaseLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        # self.side = 'Center'
        self._side = 'center'
        self._color = 'yellow'


class SideLimb(BaseLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        # self.side = 'Left'
        self._side = 'left'
        self._color = 'blue'
