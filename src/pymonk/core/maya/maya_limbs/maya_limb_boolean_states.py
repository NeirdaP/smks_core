from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_attribute_values import \
    MayaLimbAttributeValues


class  MayaLimbBooleanStates(MayaLimbAttributeValues):

    @property
    def is_root(self) -> bool:
        return self.build_type == PymonkEnum.ROOT

    @property
    def add_fk(self) -> bool:
        return self.attribute.get_value_or_default(LimbAttribute.ADD_FK)

    @property
    def add_ik(self) -> bool:
        return self.attribute.get_value_or_default(LimbAttribute.ADD_IK)

    @property
    def auto_mirror(self) -> bool:
        return self.attribute.get_value(LimbAttribute.AUTO_MIRROR)

    @property
    def auto_follow(self) -> bool:
        return self.attribute.get_value(LimbAttribute.AUTO_FOLLOW)

    @property
    def add_ribbon(self) -> bool:
        return self.attribute.get_value_or_default(
                LimbAttribute.ADD_RIBBON)

    @property
    def add_ik_spline(self) -> bool:
        return self.attribute.get_value_or_default(
                LimbAttribute.ADD_IK_SPLINE)

    @property
    def is_sided(self) -> bool:
        return self.side_index in (1, 2)

    @property
    def is_three_sided(self) -> bool:
        return self.limb_sides == 3

    @property
    def rig_mode_is_connection(self) -> bool:
        return self.rig_mode == RigMode.CONNECTION

    @property
    def rig_mode_is_constraint(self) -> bool:
        return self.rig_mode == RigMode.PARENT_CONSTRAINT

    @property
    def left_handed(self) -> bool:
        return self.attribute.get_value_or_default(LimbAttribute.LEFT_HANDED)

    @property
    def is_valid_left_handed(self) -> bool:
        """Return True if self is both left-handed and right sided."""
        return self.left_handed and self.side == SideName.RIGHT

    # def matches_build_type(self, limb_type) -> bool:
    #     return self.type == limb_type.lower()
    #
    # def matches_label(self, label) -> bool:
    #     return self.limb_label == label.lower()
    #
    # def matches_side(self, side) -> bool:
    #     return side is None or self.side == side
    #
    # def matches_increment(self, increment) -> bool:
    #     return increment is None or self.increment == increment
    #
    # def matches_namespace(self, namespace) -> bool:
    #     return namespace is None or self.namespace == namespace
