from typing import Union, Tuple

from smks_core.logging import LOGGER
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_naming_manager import (
    MayaLimbNamingManager)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class  Builder(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements = set()
        self._naming = None

    @property
    def builder_type(self):
        return self.__class__.__name__

    @property
    def limb(self) -> MayaLimb:
        return self._limb

    @property
    def root(self):
        raise NotImplementedError()

    @property
    def side(self):
        return self.limb.side

    @property
    def up_vector(self):
        return self.limb.up_vector

    @property
    def aim_vector(self):
        return self.limb.aim_vector

    @property
    def aim_vector_name(self):
        return self.limb.aim_vector_name

    @property
    def abs_aim_vector_name(self):
        return self.limb.abs_aim_vector_name

    @property
    def sections(self):
        return self.limb.sections

    @property
    def unique_label(self):
        return self.limb.unique_label

    @property
    def naming(self) -> MayaLimbNamingManager:
        if self._naming is None:
            self._naming = MayaLimbNamingManager(self.limb)
        return self._naming

    @property
    def convention(self):
        return self.naming.convention

    def get_name(self, item_type: Union[MayaNodeType, str],
                 core_name: str=None, side: str=None,
                 extra_part: str=None) -> str:
        """
        Args:
            core_name
            item_type: item type that will define the name suffix
            side
            extra_part: optional extra string to add to the end of the name

        Returns:
            Name based on limb's naming_convention, side and item_type.
        """
        if core_name is None:
            core_name = self.naming.core_name
        LOGGER.info(f'core_name: {core_name}')

        if side is None:
            side = self.naming.side
        LOGGER.info(f'side: {side}')

        if extra_part is None:
            extra_part = self.naming.extra_part
        LOGGER.info(f'extra_part: {extra_part}')

        name = self.convention.get_name(core_name, item_type, side=side,
                                        extra_part=extra_part)
        LOGGER.info(f'name: {name}')
        return name

    def build(self):
        raise NotImplementedError(f'Please implement build method for {self}')

    def delete(self):
        raise NotImplementedError(f'Please implement delete method for {self}')

    def mirror(self,
               from_side: PymonkEnum.LEFT,
               mirror_vector: Tuple[int, int, int]=(-1, 1, 1),
               custom_shapes: bool=False):
        raise NotImplementedError(f'Please implement mirror method for {self}')
