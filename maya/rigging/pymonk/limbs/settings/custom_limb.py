from smks_core.maya.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings


class Custom(CenterLimbSettings):
    def __init__(self, custom_limb_type):
        super().__init__()
        self.graph_offset = [2, -2]
        self.segments = 2
        self.length = 20
        self._custom_limb_type = custom_limb_type.lower()

    @property
    def limb_type(self):
        return self._custom_limb_type
