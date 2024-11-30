from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.abstract_limb import AbstractLimb


class Limb(AbstractLimb):
    """
    In charge of:
        hierarchy attributes and connections
    """
    def __init__(self, model):
        """
        Args:
            model: LimbModel instance such as MayaLimbModel
        """
        super().__init__()
        self._model = model

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def model(self):
        return self._model

    @property
    def is_root(self) -> bool:
        return all([self.parent is None, self.type == PymonkEnum.ROOT])
