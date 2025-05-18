from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Pelvis(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 1.5]
        self.offset = (0, -1, 0)
        # self.color = 'green'
        self.direction = (0, -1, 0)
        self.length = 0
        self.auto_follow = False

    @property
    def color(self):
        return MayaColorName.YELLOW.value
