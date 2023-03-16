from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Hand(BaseSideLimb):
    def __init__(self):
        super(Hand, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 5
