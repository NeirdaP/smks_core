from smks_core.pymonk.exceptions import PymonkException


class ExistingRootError(PymonkException): pass


class MissingRootError(PymonkException): pass


class MultipleRootsError(PymonkException): pass


class RootTypeError(PymonkException): pass
