from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Metacarpals(BaseSideLimb):
    def __init__(self):
        super(Metacarpals, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 1
        self.length = 3
        self.width = self.length
        # self.amount = 5
