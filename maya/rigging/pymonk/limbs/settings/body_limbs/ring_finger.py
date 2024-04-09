from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.finger import Finger


class RingFinger(Finger):
    def __init__(self):
        super().__init__()
        self.offset = (9.5, -.5, -2.5)
        self.length = 10
        self.spread_factor = -0.5
