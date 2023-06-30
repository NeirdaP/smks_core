from smks_core.rigging.pymonk.limbs.limb_settings.body_limbs.finger import Finger


class IndexFinger(Finger):
    def __init__(self):
        super(IndexFinger, self).__init__()
        self.offset = (9.5, -.5, 2.5)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
