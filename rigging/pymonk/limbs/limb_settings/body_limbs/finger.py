from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Finger(BaseSideLimb):
    def __init__(self):
        super(Finger, self).__init__()
        self.graph_offset = [3, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
