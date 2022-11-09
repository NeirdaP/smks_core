from smks_core.rigging.pymonk.limb_settings.base_limb import CenterLimb


class Mouth(CenterLimb):
    def __init__(self):
        super(Mouth, self).__init__()
        self.graph_offset = [0, -80]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)
