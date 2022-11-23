from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Leg(SideLimb):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [80, 40]
        # self.segments = 2
        self.segments = 3
        self.offset = (5, -5, 0)
        self.direction = (0, -1, 0)
        # self.length = 25
        self.length = 50
        self.ik_fk = 1
