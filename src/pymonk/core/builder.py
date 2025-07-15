from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.limb_model import LimbModel
from smks_core.src.pymonk.core.limbs.base_limb_extension import (
    BaseLimbExtension)
from smks_core.src.pymonk.core.limbs.limb import Limb
from smks_core.src.python.maths.vectors.data_formats import Vector3


class Builder(BaseLimbExtension):
    def __init__(self, limb: Limb):
        super().__init__(limb)
        self.allowed_elements = set()
        self._naming = None
        self._fk_joints = None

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
    def model_name(self) -> str:
        return str(self.model)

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
               mirror_vector: Vector3=MIRROR_VECTOR,
               custom_shapes: bool=False):
        raise NotImplementedError(f'Please implement mirror method for {self}')
