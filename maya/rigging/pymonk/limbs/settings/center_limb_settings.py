from smks_core.maya.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class CenterLimbSettings(LimbSettings):
    def __init__(self):
        super().__init__()
        self.side = PymonkEnum.CENTER

        self.offset = self.direction
