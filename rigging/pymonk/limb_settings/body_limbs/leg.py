from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Leg(SideLimb):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [80, 40]
        self.segments = 2
        self.offset = (5, -5, 0)
        self.direction = (0, -1, 0)
        self.up_direction = (0, 0, 1)
        self.length = 42.5
        self.ik_fk = 1
