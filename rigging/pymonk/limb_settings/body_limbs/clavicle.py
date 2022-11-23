from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Clavicle(SideLimb):
    def __init__(self):
        super(Clavicle, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (1, 4, 0)
        self.segments = 1
        self.length = 10
