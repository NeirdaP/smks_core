from smks_core.rigging.pymonk.limbs.base_limb import CenterLimb


class Head(CenterLimb):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -60]
        self._color = 'green'
