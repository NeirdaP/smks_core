
class NormalError(Exception):
    def __init__(self, message):
        super(NormalError, self).__init__(message)


class DeprecatedError(Exception):
    def __init__(self, message):
        super(DeprecatedError, self).__init__(message)
