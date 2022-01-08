"""Custom Exception Definition module for rigging.eye objects."""


class EyeLocSelectionError(Exception):
    def __init__(self, message):
        super(EyeLocSelectionError, self).__init__(message)


class ModelError(Exception):
    def __init__(self, message):
        super(ModelError, self).__init__(message)


class EditUvInactiveError(Exception):
    def __init__(self, message):
        super(EditUvInactiveError, self).__init__(message)


class EditUvAlreadyActiveError(Exception):
    def __init__(self, message):
        super(EditUvAlreadyActiveError, self).__init__(message)


class ReferencedGeometryError(Exception):
    def __init__(self, message):
        super(ReferencedGeometryError, self).__init__(message)


class NoEyeMeshesError(Exception):
    def __init__(self, message):
        super(NoEyeMeshesError, self).__init__(message)
