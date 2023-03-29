from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Leg(BaseSideLimb):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [80, 40]
        self.segments = 2
        self.offset = (5, -5, 0)
        self.direction = (0, -1, 0)
        self.up_direction = (0, 0, 1)
        self.length = 42.5
        self.add_ik = True
