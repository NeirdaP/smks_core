from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.limbs.settings.three_sides_limb_settings import(
    ThreeSidesLimbSettings)


class CenteredOrifice(ThreeSidesLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'OrificeGuideBuilder'), ]


class SidedOrifice(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)
