from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb


class Head(CenterLimb):
    def __init__(self):
        super(Head, self).__init__()
        self.graph_offset = [0, -60]
        self.color = 'green'
