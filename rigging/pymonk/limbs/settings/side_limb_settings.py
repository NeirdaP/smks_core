from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class SideLimbSettings(LimbSettings):
    def __init__(self):
        super(SideLimbSettings, self).__init__()
        self.side = PymonkEnum.LEFT
        # self.color = PymonkEnum.BLUE

        self.direction = (1, 0, 0)
        self.up_direction = (0, 0, -1)
        self.offset = self.direction
