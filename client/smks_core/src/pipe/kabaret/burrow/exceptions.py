from smks_core.src.pipe.exceptions import PipeException


class BakeOutputError(PipeException): pass


class NoBurrowTaskError(PipeException): pass


class NoBurrowAssetDataDirectoryError(PipeException): pass
