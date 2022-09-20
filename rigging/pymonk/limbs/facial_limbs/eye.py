from smks_core.rigging.pymonk.limbs._abstract_limbs import SideLimb


class Eye(SideLimb):
    def __init__(self):
        super(Eye, self).__init__()
        self.graph_offset = [60, -60]
