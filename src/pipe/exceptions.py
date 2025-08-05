from smks_core.src.exceptions import SupaException


class UnidentifiedAssetError(SupaException): pass


class DirectoryError(SupaException): pass


class NoResultSetError(SupaException): pass


class EmptyResultSetError(SupaException): pass


class SceneTypeError(SupaException): pass


class NoBurrowTaskError(SupaException): pass


class NoAssetDataDirectoryError(SupaException): pass
