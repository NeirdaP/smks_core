from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)


class LowerEyelid(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [4, -12]
        self.shape_preset = 'HalfMoon'
        self.segments = 1
        self.shape_direction = (0, -1, 0)
