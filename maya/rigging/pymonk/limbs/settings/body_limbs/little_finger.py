from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.finger import Finger


class LittleFinger(Finger):
    def __init__(self):
        super().__init__()
        self.offset = (8.5, -1, -5)
        self.length = 10
        self.spread_factor = -1
        self.cup_factor = 1
