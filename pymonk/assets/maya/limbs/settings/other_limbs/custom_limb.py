from smks_core.pymonk.assets.maya.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Custom(CenterLimbSettings):
    def get_limb_label(self):
        return self._limb_label

    def __init__(self, limb_label: str):
        super().__init__()
        self._limb_label = limb_label.lower()

        self.graph_offset = [2, -2]
        self.segments = 1
        self.length = 20
