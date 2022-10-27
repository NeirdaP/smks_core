class CoreNameError(Exception):
    def __init__(self, message):
        super(CoreNameError, self).__init__(message)


class EmptyNameError(Exception):
    def __init__(self, message):
        super(EmptyNameError, self).__init__(message)


class MultipleSidesError(Exception):
    def __init__(self, message):
        super(MultipleSidesError, self).__init__(message)
