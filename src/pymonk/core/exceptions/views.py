from smks_core.src.exceptions import SupaException
from smks_core.src.pymonk.core.exceptions import PymonkException


class MoreThaOneLimbError(PymonkException): pass


class MoreThaOneAnimError(PymonkException): pass


class GraphFocusError(PymonkException): pass


class NotInitialiazedJobError(PymonkException): pass


class MissingDialogError(PymonkException): pass


class NoControllerError(SupaException): pass


class NoLayoutError(SupaException): pass
