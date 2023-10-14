from abc import abstractmethod
from smks_core.rigging.pymonk.limbs._abstract_limb import _AbstractLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.abstract_pymel_limb import \
    AbstractPymelLimb


class Limb(_AbstractLimb):
    """
    Class that controls a Limb (considered a model)
    """

    _LIMB_MODEL_TYPE = None

    def __init__(self):
        super().__init__()
        self._LIMB_TYPE = self.__class__
