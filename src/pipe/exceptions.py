from smks_core.src.exceptions import SupaException


class NoResultSetError(SupaException):
    pass


class EmptyResultSetError(SupaException):
    pass


class SceneTypeError(SupaException):
    pass
