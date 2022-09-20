from smks_core.rigging.pymonk.limbs._abstract_limbs import CenterLimb


class Neck(CenterLimb):
    def __init__(self):
        super(Neck, self).__init__()
        self.graph_offset = [0, -60]
