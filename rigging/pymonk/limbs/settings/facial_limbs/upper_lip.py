from smks_core.rigging.pymonk.limbs.settings.three_sides_limb_settings import \
    ThreeSidesLimbSettings

from smks_core.rigging.pymonk.builders.guide_builders.simple_guide_builder import SimpleGuideBuilder


class UpperLip(ThreeSidesLimbSettings):
    def __init__(self):
        super(UpperLip, self).__init__()
        self.graph_offset = [0, -2]
        self.shape_preset = 'sphere'
        self.shape_direction = (0, 0, 1)
        self.segments = 3
        self.add_ribbon = True
        self.sections = 5

    def get_guide_builder(self, pymel_limb):
        return SimpleGuideBuilder(pymel_limb, self)
