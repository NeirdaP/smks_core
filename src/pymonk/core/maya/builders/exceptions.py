from smks_core.src.exceptions import SupaException
from smks_core.src.pymonk.core.exceptions import PymonkException


class NoSkinJointsError(SupaException): pass


class MirrorLimbSkipError(PymonkException): pass
