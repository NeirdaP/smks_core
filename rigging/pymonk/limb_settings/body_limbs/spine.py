from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Spine(BaseCenterLimb):
    def __init__(self):
        super(Spine, self).__init__()
        self.graph_offset = [0, -70]
        self.segments = 2
        self.length = 20
        self.ribbon = True
        self.ribbon_sections = 5
        self.add_mid_anims = False
        self.auto_follow = True
