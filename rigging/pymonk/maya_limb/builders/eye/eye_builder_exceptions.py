from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    PymonkException


class EyeLocSelectionError(PymonkException):
    pass


class ModelError(PymonkException):
    pass


class EditUvInactiveError(PymonkException):
    pass


class EditUvAlreadyActiveError(PymonkException):
    pass


class MayaNodeTypeError(PymonkException):
    pass


class ReferencedGeometryError(PymonkException):
    pass


class NoEyeMeshesError(PymonkException):
    pass
