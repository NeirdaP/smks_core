

class NamingConventionTypeError(Exception):
    def __init__(self, message):
        super(NamingConventionTypeError, self).__init__(message)


class GlobalScaleError(Exception):
    def __init__(self, message):
        super(GlobalScaleError, self).__init__(message)
