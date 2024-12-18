from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class MayaLimbNamingManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)
        self.core_name = None
        self.side = None
        self.extra_part = None

    @property
    def limb(self) -> MayaLimb:
        return self._limb
