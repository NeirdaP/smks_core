from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb


class Fingers(BaseSideLimb):
    def __init__(self):
        super(Fingers, self).__init__()
        self.graph_offset = [0, 1]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
        self.width = self.length
        self.amount = 5
