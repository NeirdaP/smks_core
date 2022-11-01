from smks_core.rigging.pymonk.limbs.base_limb import CenterLimb


class Neck(CenterLimb):
    def __init__(self):
        super(Neck, self).__init__()
        self.graph_offset = [0, -60]
