from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Leg(SideLimb):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [0, 80]
        self.segments = 3
