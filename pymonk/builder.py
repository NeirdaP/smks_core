from typing import Tuple

from smks_core.maya.naming_conventions.sides import SideName
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limb_model import LimbModel
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb


class Builder(BaseLimbExtension):
    def __init__(self, limb: Limb):
        super().__init__(limb)
        self.allowed_elements = set()
        self._naming = None

    @property
    def builder_type(self):
        return self.__class__.__name__

    @property
    def limb(self) -> Limb:
        return self._limb

    @property
    def model(self) -> LimbModel:
        return self.limb.model

    @property
    def root(self):
        raise NotImplementedError()

    @property
    def side(self):
        return self.limb.side

    @property
    def build_type(self):
        return self.limb.build_type

    @property
    def increment(self):
        return self.limb.increment

    @property
    def naming(self):
        raise NotImplementedError('Please implement first')

    @property
    def convention(self):
        return self.naming.convention

    def build(self):
        raise NotImplementedError(f'Please implement build method for {self}')

    def delete(self):
        raise NotImplementedError(f'Please implement delete method for {self}')

    def mirror(self,
               from_side: SideName.LEFT,
               mirror_vector: Tuple[int, int, int]=(-1, 1, 1),
               custom_shapes: bool=False):
        raise NotImplementedError(f'Please implement mirror method for {self}')
