from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Finger(SideLimbSettings):
    def __init__(self):
        super(Finger, self).__init__()
        self.graph_offset = [3, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
