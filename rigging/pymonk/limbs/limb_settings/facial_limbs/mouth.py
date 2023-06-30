from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Mouth(BaseCenterLimb):
    def __init__(self):
        super(Mouth, self).__init__()
        self.graph_offset = [0, -2]
        self.shape_preset = 'Arrow4'
        self.shape_direction = (0, 0, 1)
