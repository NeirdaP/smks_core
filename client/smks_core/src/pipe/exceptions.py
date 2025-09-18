from smks_core.src.exceptions import SupaException


class PipeException(SupaException): pass


class DirectoryError(PipeException): pass


class NoResultSetError(PipeException): pass


class EmptyResultSetError(PipeException): pass


class SceneTypeError(PipeException): pass


class InvalidAssetDataDirectoryError(PipeException): pass

class NoAssetDataDirectoryError(PipeException): pass


class NoPipeProjectNameError(PipeException): pass


class NoPipeAssetError(PipeException): pass


class NoPipeAssetNameError(PipeException): pass


class NoPipeTaskError(PipeException): pass


class NoPipeDataDirectoryError(PipeException): pass


class NoPipeAssetDataDirectoryError(PipeException): pass


class NoPipeTaskIndexError(PipeException): pass


class NoPipeAnimDataDirectoryError(PipeException): pass


class NoPipeAssetTaskDataDirectoryError(PipeException):
    pass


class NoPipeAssetTaskSkinningDataDirectoryError(PipeException):
    pass


class NoInitializedPipeDirectory(PipeException): pass
