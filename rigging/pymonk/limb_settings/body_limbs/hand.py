from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Hand(SideLimb):
    def __init__(self):
        super(Hand, self).__init__()
        self.graph_offset = [70, 0]
        # self.offset = (15, 0, 0)
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 10
