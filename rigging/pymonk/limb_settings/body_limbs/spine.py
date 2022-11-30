from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb


class Spine(CenterLimb):
    def __init__(self):
        super(Spine, self).__init__()
        self.graph_offset = [0, -100]
        self.segments = 2
        self.length = 20
