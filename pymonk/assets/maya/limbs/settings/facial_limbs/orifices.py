from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.three_sides_limb_settings\
    import ThreeSidesLimbSettings


class CenteredOrifice(ThreeSidesLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)


class SidedOrifice(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)
