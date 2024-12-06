from smks_core.pymonk.limbs.limb import Limb
from smks_core.python.object_types import check_type


class BaseLimbExtension(object):
    def __init__(self, limb):
        super().__init__()
        check_type(limb, Limb, 'limb')
        self._limb = limb

    def __repr__(self):
        return f'{self.__class__.__name__}({self.limb.sided_unique_label})'

    @property
    def limb(self):
        return self._limb
