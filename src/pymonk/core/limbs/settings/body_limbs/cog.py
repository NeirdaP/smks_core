from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Cog(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.length = 1

        # Maya scene coordinates
        self.offset = (0, 49, 0)

        # QGraphicsScene coordinates
        self.graph_offset = [0, -7.5]

    @property
    def color(self):
        return MayaColorName.GREEN.value
