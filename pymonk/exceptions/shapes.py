from smks_core.pymonk.exceptions import PymonkException


class ShapePresetError(PymonkException): pass


class ShapeTypeError(PymonkException): pass


class NoShapeDataError(PymonkException): pass


class MissingShapeError(PymonkException): pass


class ReferencedGeometryError(PymonkException): pass
