from smks_core.rigging.pymonk.limb_settings.body_limbs.finger import Finger


class RingFinger(Finger):
    def __init__(self):
        super(RingFinger, self).__init__()
        self.graph_offset = [110, -50]
        self.offset = (9.5, -.5, -2.5)
        self.length = 10
