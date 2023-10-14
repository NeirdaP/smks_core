from smks_core.rigging.pymonk.builders.guide_builders.simple_guide_builder import SimpleGuideBuilder
from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class ThreeSidesLimbSettings(CenterLimbSettings):
    def __init__(self):
        super(ThreeSidesLimbSettings, self).__init__()
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
        self.limb_sides = 3

    def get_guide_builder(self, pymel_limb):
        return SimpleGuideBuilder(pymel_limb, self)
