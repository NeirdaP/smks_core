from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Nose(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -10]
        self.shape_preset = 'Arrow4'
        self.segments = 1
        self.shape_direction = (0, 0, 1)
