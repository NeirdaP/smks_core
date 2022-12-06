from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Sole(SideLimb):
    def __init__(self):
        super(Sole, self).__init__()
        self.graph_offset = [0, 40]
        self.offset = (0, 0, 0)
        self.segments = 3
        self.length = 7.14
        self.direction = (0, 0, -1)
        self.up_direction = (1, 0, 0)
        self.width = self.length * .66
