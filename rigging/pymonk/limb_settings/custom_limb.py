from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Custom(BaseCenterLimb):
    def __init__(self):
        super(Custom, self).__init__()
        self.graph_offset = [60, -60]
        self.segments = 2
        self.length = 20
