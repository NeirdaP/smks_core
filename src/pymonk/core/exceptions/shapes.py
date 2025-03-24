from smks_core.src.pymonk.core.exceptions import PymonkException


class ShapePresetError(PymonkException): pass


class ShapeTypeError(PymonkException): pass


class NoShapeDataError(PymonkException): pass


class MissingShapeError(PymonkException): pass


class ReferencedGeometryError(PymonkException): pass
