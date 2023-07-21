from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb


class Custom(BaseCenterLimb):
    def __init__(self, custom_limb_type):
        super(Custom, self).__init__()
        self.graph_offset = [60, -60]
        self.segments = 2
        self.length = 20
        self._custom_limb_type = custom_limb_type.lower()

    @property
    def limb_type(self):
        return self._custom_limb_type
