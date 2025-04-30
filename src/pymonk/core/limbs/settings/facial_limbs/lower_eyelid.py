from smks_core.src.pymonk.core.limbs.settings.facial_limbs._eyelid import \
    _Eyelid


class LowerEyelid(_Eyelid):
    def __init__(self):
        super().__init__()
        self.graph_offset = [4, -12]
        self.shape_preset = 'HalfMoon'
        self.segments = 1
        self.shape_direction = (0, -1, 0)
