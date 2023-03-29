from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Arm(BaseSideLimb):
    def __init__(self):
        super(Arm, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (0, 0, 0)
        self.segments = 2
        self.length = 30
        self.add_ik = True
