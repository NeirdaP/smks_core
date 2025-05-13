from smks_core.src.pymonk.core.limbs.settings.facial_limbs.orifices import (
    CenteredOrifice)


class Mouth(CenteredOrifice):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.segments = 3
        self.shape_direction = (0, 0, 1)
