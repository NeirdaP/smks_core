"""Custom Exception Definition module for rigging.eye objects."""


class EyeLocSelectionError(Exception):
    def __init__(self, message):
        super(EyeLocSelectionError, self).__init__(message)


class StoredModelError(Exception):
    def __init__(self, message):
        super(StoredModelError, self).__init__(message)


class EditUvStateError(Exception):
    def __init__(self, message):
        super(EditUvStateError, self).__init__(message)
