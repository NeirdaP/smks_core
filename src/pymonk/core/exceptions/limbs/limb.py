from smks_core.src.pymonk.core.exceptions import PymonkException


class LimbCreationError(PymonkException): pass


class LimbSideError(PymonkException): pass


class MultipleChildrenLimbsError(PymonkException): pass


class NoMirrorLimbError(PymonkException): pass


class LimbTypeError(PymonkException): pass


class ColorError(PymonkException): pass


class TooManyLimbsError(PymonkException): pass


class NoFootError(PymonkException): pass


class FollowerError(PymonkException): pass


class FollowerCycleError(PymonkException): pass


class MissingBuildTypeAttributeError(PymonkException): pass
