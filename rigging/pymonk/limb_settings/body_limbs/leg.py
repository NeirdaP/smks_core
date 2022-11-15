from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Leg(SideLimb):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [40, 40]
        self.segments = 3
        self.direction = (0, -1, 0)
