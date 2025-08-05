from smks_core.src.pymonk.core.exceptions import PymonkException


class ExistingRootError(PymonkException): pass


class MissingRootError(PymonkException): pass


class MultipleRootsError(PymonkException): pass


class RootTypeError(PymonkException): pass


class InvalidPathError(PymonkException): pass
