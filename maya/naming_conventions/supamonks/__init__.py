from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)

from smks_core.maya.naming_conventions.supamonks.constants import (
    SIDES, TYPES, ATTRIBUTES, SPECIAL_CORE_NAMES, SETS)


class Supamonks(NamingConvention):

    def __init__(self):
        super().__init__()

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
