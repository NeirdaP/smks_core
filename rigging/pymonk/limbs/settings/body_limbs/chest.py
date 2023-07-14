from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Chest(CenterLimbSettings):
    def __init__(self):
        super(Chest, self).__init__()
        self.graph_offset = [0, -2]
        # self.offset = (0, 5, 0)
        self.segments = 1
        self.length = 5
        self.add_ribbon = False
