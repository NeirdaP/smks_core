from typing import List

from pymel.core.nodetypes import Transform

from smks_core.pymonk.exceptions import LimbTypeError
from smks_core.pymonk.maya.builders.limb_initializers.root_limb_initializer\
    import RootLimbInitializer
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_managers.maya_root_limb_attribute_value_manager import (
    MayaRootLimbAttributeManager)


class MayaRootLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)
        if not f'{maya_limb_model}' == 'root_limb':
            raise LimbTypeError(f'Expected root, got: {maya_limb_model}')

    def initialize(self, limb_settings):
        return RootLimbInitializer(self, limb_settings)

    @property
    def attribute(self):
        if self._attribute is None:
            self._attribute = MayaRootLimbAttributeManager(self)
        return self._attribute

    # Elements
    @property
    def msh_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.MSH_GRP)

    @property
    def protected_groups(self) -> List[Transform]:
        return self.elements.get_list(AttributeRegistry.PROTECTED_ELEMENTS)

    @property
    def guides_grp(self) -> Transform:
        return self.elements.get_single(AttributeRegistry.GUIDES_GRP)
