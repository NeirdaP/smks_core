from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Squint(BaseCenterLimb):
    def __init__(self):
        super(Squint, self).__init__()
        self.graph_offset = [0, -1.5]
        self.segments = 1
        self.length = 5
        self.add_ribbon = False
        self.ribbon_sections = 5
        self.add_mid_anims = False
        self.auto_follow = False