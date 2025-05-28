from smks_core.src.exceptions import SupaException
from smks_core.src.pymonk.core.exceptions import PymonkException


class MayaNodeTypeError(PymonkException): pass


class RotateOrderMismatchError(SupaException):
    pass
