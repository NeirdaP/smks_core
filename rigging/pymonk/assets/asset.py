from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Asset(MayaLimb):
    def __init__(self, model=None):
        super().__init__(model=model, parent=None)
        self._LIMB_TYPE = None

    def _init_from_model(self):
        super()._init_from_model()
        assert self.type == PymonkEnum.ROOT
