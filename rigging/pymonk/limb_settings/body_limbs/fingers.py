from smks_core.rigging.pymonk.limb_settings.base_limb import SideLimb


class Fingers(SideLimb):
    def __init__(self):
        super(Fingers, self).__init__()
        self.graph_offset = [0, 40]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
        self.width = self.length
        self.amount = 5
