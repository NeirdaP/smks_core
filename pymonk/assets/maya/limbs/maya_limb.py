from smks_core.pymonk.assets.limb import Limb
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)


class MayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    _LIMB_MODEL_TYPE = MayaLimbModel

    def __init__(self):
        super().__init__()
        self._model = None

    @property
    def model(self):
        raise NotImplementedError('Please implement model property.')
