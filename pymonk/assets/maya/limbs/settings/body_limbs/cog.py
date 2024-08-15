from smks_core.pymonk.assets.maya.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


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
        return PymonkEnum.GREEN
