from smks_core.maya.rigging.pymonk.limbs._abstract_limb import _AbstractLimb


class Limb(_AbstractLimb):
    """
    Class that controls a Limb (considered a model)
    """

    _LIMB_MODEL_TYPE = None

    def __init__(self):
        super().__init__()
        self._LIMB_TYPE = self.__class__
