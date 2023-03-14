from smks_core.rigging.pymonk.limb_settings.body_limbs.finger import Finger


class ThumbFinger(Finger):
    def __init__(self):
        super(ThumbFinger, self).__init__()
        self.graph_offset = [0, 70]
        self.offset = (2, -3, 5)
        self.up_direction = (0, -1, 0)
        self.segments = 2
        self.length = 10
