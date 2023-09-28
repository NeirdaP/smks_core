from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Mouth(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -5]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)
