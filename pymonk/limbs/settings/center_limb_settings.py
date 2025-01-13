from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings


class CenterLimbSettings(LimbSettings):
    def __init__(self):
        super().__init__()
        self.side = SupaSide.CENTER

        self.offset = self.direction
