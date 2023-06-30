from smks_core.utils.maya.exceptions import SupaException


class EmptyNameError(SupaException):
    pass


class MultipleSidesError(SupaException):
    pass


class ItemTypeError(SupaException):
    pass


class AttributeTypeError(SupaException):
    pass


class SpecialCoreNameError(SupaException):
    pass


class SetTypeError(SupaException):
    pass
