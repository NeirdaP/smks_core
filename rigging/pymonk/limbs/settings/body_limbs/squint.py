from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Squint(CenterLimbSettings):
    def __init__(self):
        super(Squint, self).__init__()
        self.graph_offset = [0, -1.5]
        self.segments = 1
        self.length = 5
        self.add_ribbon = False
        self.sections = 5
        self.add_mid_anims = False
        self.auto_follow = False