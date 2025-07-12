from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings


class SideLimbSettings(LimbSettings):
    def __init__(self):
        super().__init__()
        self.side = SideName.LEFT
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
