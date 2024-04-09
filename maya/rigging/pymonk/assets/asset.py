from smks_core.maya.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Asset(MayaLimb):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._LIMB_TYPE = None

    def _init_from_model(self):
        super()._init_from_model()
        assert self.type == PymonkEnum.ROOT
