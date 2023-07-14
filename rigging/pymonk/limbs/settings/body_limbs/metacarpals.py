from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Metacarpals(SideLimbSettings):
    def __init__(self):
        super(Metacarpals, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 1
        self.length = 3
        self.width = self.length
        # self.amount = 5
