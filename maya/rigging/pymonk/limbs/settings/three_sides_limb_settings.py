from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class ThreeSidesLimbSettings(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
        self.limb_sides = 3
        self._conditional_guide_builders = [(True, 'SimpleGuideBuilder'),]
