from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Finger(SideLimb):
    def __init__(self):
        super(Finger, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
