from collections import OrderedDict

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limbs.maya_limb_attribute_values import (
    MayaLimbAttributeValues)


class MayaLimbBooleanStates(MayaLimbAttributeValues):
    @property
    def add_fk(self) -> bool:
        return self.attribute.get_value_or_default(AttributeRegistry.ADD_FK)

    @property
    def add_ik(self) -> bool:
        return self.attribute.get_value_or_default(AttributeRegistry.ADD_IK)

    @property
    def auto_mirror(self) -> bool:
        return self.attribute.get_value(AttributeRegistry.AUTO_MIRROR)

    @property
    def auto_follow(self) -> bool:
        return self.attribute.get_value(AttributeRegistry.AUTO_FOLLOW)

    @property
    def add_ribbon(self) -> bool:
        return self.attribute.get_value_or_default(
                AttributeRegistry.ADD_RIBBON)

    @property
    def add_ik_spline(self) -> bool:
        return self.attribute.get_value_or_default(
                AttributeRegistry.ADD_IK_SPLINE)

    def matches_build_type(self, limb_type) -> bool:
        return self.type == limb_type.lower()

    def matches_label(self, label) -> bool:
        return self.limb_label == label.lower()

    def matches_side(self, side) -> bool:
        return side is None or self.side == side

    def matches_increment(self, increment) -> bool:
        return increment is None or self.increment == increment

    def matches_namespace(self, namespace) -> bool:
        return namespace is None or self.namespace == namespace

    @property
    def is_root(self) -> bool:
        return all([self.parent is None,
                    self.build_type == PymonkEnum.ROOT])

    @property
    def is_sided(self) -> bool:
        return self.side_index in (1, 2)
