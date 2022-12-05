from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Foot(SideLimb):
    def __init__(self):
        super(Foot, self).__init__()
        self.graph_offset = [0, 70]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 4
        self.direction = (0, -.5, 1)
        self.up_direction = (0, 1, 0)
        self.width = self.length * .66
