from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class CenterLimbSettings(LimbSettings):
    def __init__(self):
        super(CenterLimbSettings, self).__init__()
        self.side = PymonkEnum.CENTER
        # self.color = PymonkEnum.YELLOW

        self.offset = self.direction
