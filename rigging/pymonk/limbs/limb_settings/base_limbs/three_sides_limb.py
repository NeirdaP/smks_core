from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class ThreeSidesLimb(BaseCenterLimb):
    def __init__(self):
        super(ThreeSidesLimb, self).__init__()
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
        self.limb_sides = 3
