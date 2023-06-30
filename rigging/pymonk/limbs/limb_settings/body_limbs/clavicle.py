from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Clavicle(BaseSideLimb):
    def __init__(self):
        super(Clavicle, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (1, 4, 0)
        self.segments = 1
        self.length = 10
