from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Arm(SideLimb):
    def __init__(self):
        super(Arm, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (5, 0, 0)
        # self.segments = 2
        # self.length = 15
        self.segments = 3
        self.length = 30
        self.ik_fk = 1
