from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)


class Eyebrow(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -14]
        self.shape_preset = 'Square'
        self.segments = 1
        self.shape_direction = (0, 0, 1)
