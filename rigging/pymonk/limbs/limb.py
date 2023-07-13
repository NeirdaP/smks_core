from abc import abstractmethod
from smks_core.rigging.pymonk.limbs._abstract_limb import _AbstractLimb


class Limb(_AbstractLimb):
    """
    Class that controls a Limb (considered a model)
    """

    @abstractmethod
    def initialize_limb_model(self):
        pass

    def __init__(self):
        super(Limb, self).__init__()
