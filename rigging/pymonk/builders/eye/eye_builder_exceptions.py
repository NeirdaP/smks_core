from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import PymonkException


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
