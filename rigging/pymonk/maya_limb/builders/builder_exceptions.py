class MissingRootGuidesError(Exception):
    def __init__(self, message):
        super(MissingRootGuidesError, self).__init__(message)


class ExistingGuidesError(Exception):
    def __init__(self, message):
        super(ExistingGuidesError, self).__init__(message)


class LimbLengthError(Exception):
    def __init__(self, message):
        super(LimbLengthError, self).__init__(message)
