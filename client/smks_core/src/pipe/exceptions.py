from smks_core.src.exceptions import SupaException


class UnidentifiedPipeAssetError(SupaException): pass


class DirectoryError(SupaException): pass


class NoResultSetError(SupaException): pass


class EmptyResultSetError(SupaException): pass


class SceneTypeError(SupaException): pass


class NoAssetDataDirectoryError(SupaException): pass

class NoPipeAssetDataDirectoryError(SupaException): pass


class NoDataDirectoryError(SupaException): pass


class NoPipeTaskError(SupaException): pass


class NoPipeProjectNameError(SupaException): pass


class TaskNameError(SupaException): pass
