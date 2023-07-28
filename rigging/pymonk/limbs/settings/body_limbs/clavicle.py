from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Clavicle(SideLimbSettings):
    def __init__(self):
        super(Clavicle, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (1, 4, 0)
        self.segments = 1
        self.length = 10
