from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class UpperTeeth(BaseCenterLimb):
    def __init__(self):
        super(UpperTeeth, self).__init__()
        self.graph_offset = [0, 1.5]
        self.segments = 1
        self.offset = (0, 5, 0)
        self.length = 2
        self.direction = (0, 1, 0)
        self.up_direction = (0, 0, -1)
        self.add_ribbon = False
        self.ribbon_sections = 5
