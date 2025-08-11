from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.naming_conventions.supamonks.constants import (
    SIDES, ATTRIBUTES, SPECIAL_CORE_NAMES, SETS, TYPES)


class Supamonks(MayaNamingConvention):
    @property
    def sides(self):
        return SIDES

    @property
    def types(self):
        return TYPES

    @property
    def attributes(self):
        return ATTRIBUTES

    @property
    def special_core_names(self):
        return SPECIAL_CORE_NAMES

    @property
    def sets(self):
        return SETS
