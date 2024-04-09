from smks_core.maya.rigging.pymonk.limbs.settings.three_sides_limb_settings import \
    ThreeSidesLimbSettings


class LowerLip(ThreeSidesLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 2]
        self.shape_preset = 'Sphere'
        self.shape_direction = (0, 0, 1)
        self.segments = 3
        self.add_ribbon = True
        self.sections = 5
        self._conditional_guide_builders = [(True, 'SimpleGuideBuilder'),]
