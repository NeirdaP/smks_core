from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings


class SideLimbSettings(LimbSettings):
    def __init__(self):
        super().__init__()
        self.side = SupaSide.LEFT
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
