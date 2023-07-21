from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Neck(BaseCenterLimb):
    def __init__(self):
        super(Neck, self).__init__()
        self.graph_offset = [0, -1.5]
        self.offset = (0, 5, 0)
        self.length = 5
        self.add_ribbon = False
        self.ribbon_sections = 5
