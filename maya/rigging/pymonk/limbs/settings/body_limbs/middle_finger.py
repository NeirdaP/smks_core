from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs.finger import Finger


class MiddleFinger(Finger):
    def __init__(self):
        super().__init__()
        self.offset = (10, 0, 0)
        self.length = 10
        self.spread_factor = 0
