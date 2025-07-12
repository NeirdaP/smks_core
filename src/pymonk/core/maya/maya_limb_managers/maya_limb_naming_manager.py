from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.pymonk.core.limbs.base_limb_extension import (
    BaseLimbExtension)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class MayaLimbNamingManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)
        self.core_name = None
        self.side = None
        self.extra_part = None
        self._naming_convention = None

    @property
    def limb(self) -> MayaLimb:
        return self._limb

    @property
    def convention(self) -> MayaNamingConvention:
        return self.limb.naming_convention
