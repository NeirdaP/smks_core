from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings


class CenterLimbSettings(LimbSettings):
    def __init__(self):
        super().__init__()
        self.side = SideName.CENTER

        self.offset = self.direction
