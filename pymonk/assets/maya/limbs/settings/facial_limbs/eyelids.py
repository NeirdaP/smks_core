from smks_core.pymonk.assets.maya.limbs.settings.facial_limbs.orifices import SidedOrifice


class Eyelids(SidedOrifice):
    def __init__(self):
        super().__init__()
        self.graph_offset = [4, -12]
        self.shape_preset = 'HalfMoon'
        self.segments = 3
        self.shape_direction = (0, -1, 0)
