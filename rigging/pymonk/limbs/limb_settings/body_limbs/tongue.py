from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Tongue(BaseCenterLimb):
    def __init__(self):
        super(Tongue, self).__init__()
        self.graph_offset = [0, 4]
        self.graph_direction = (0, 1)
        self.segments = 3
        self.offset = (0, 5, 0)
        self.length = 5
        self.direction = (0, 0, 1)
        self.up_direction = (0, 1, 0)
        self.add_ribbon = True
        self.ribbon_sections = 5
