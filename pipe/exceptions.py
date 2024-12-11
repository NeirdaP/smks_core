from smks_core.exceptions import SupaException


class NoResultSetError(SupaException):
    pass


class EmptyResultSetError(SupaException):
    pass


class SceneTypeError(SupaException):
    pass
