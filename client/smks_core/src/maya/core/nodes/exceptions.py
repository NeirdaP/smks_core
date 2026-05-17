from __future__ import annotations

from smks_core.src.exceptions import SupaException


class NoSkinClusterError(SupaException): pass


class MayaNodeTypeError(SupaException): pass


class MayaNodeNameError(SupaException): pass


class MayaCycleError(SupaException):
    pass


class NodeNotFoundError(SupaException):
    pass
