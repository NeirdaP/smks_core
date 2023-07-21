from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Spine(BaseCenterLimb):
    def __init__(self):
        super(Spine, self).__init__()
        self.graph_offset = [0, -2]
        self.graph_direction = (0, 1)
        self.segments = 2
        self.length = 20
        self.add_ribbon = True
        self.ribbon_sections = 5
        self.add_mid_anims = False
        self.auto_follow = True
