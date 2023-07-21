from smks_core.rigging.pymonk.limbs.limb_settings.body_limbs.finger import Finger


class MiddleFinger(Finger):
    def __init__(self):
        super(MiddleFinger, self).__init__()
        self.offset = (10, 0, 0)
        self.length = 10
