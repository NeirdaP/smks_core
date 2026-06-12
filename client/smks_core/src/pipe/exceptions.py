from smks_core.src.exceptions import SupaException


class PipeException(SupaException): pass


class DirectoryError(PipeException): pass


class NoResultSetError(PipeException): pass


class EmptyResultSetError(PipeException): pass


class SceneTypeError(PipeException): pass


class InvalidDirectoryError(PipeException): pass

class NoRootDataDirectoryError(PipeException): pass


class NoPipeProjectNameError(PipeException): pass


class NoPipeAssetError(PipeException): pass


class NoPipeAssetNameError(PipeException): pass


class NoPipeTaskError(PipeException): pass


class NoPipeDataDirectoryError(PipeException): pass


class NoPipeRootDataDirectoryError(PipeException): pass


class NoAutomaticRootDataDirectoryError(PipeException): pass


class NoPipeTaskIndexError(PipeException): pass


class NoPipeAnimDataDirectoryError(PipeException): pass


class NoPipeAssetTaskDataDirectoryError(PipeException):
    pass


class NoPipeAssetTaskSkinningDataDirectoryError(PipeException):
    pass


class NoInitializedPipeDirectory(PipeException): pass
