from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Arm(SideLimb):
    def __init__(self):
        super(Arm, self).__init__()
        self.graph_offset = [80, 0]
        self.segments = 3
        self.length = 30