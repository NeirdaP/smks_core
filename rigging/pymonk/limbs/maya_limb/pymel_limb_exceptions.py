class ExistingRootError(Exception):
    def __init__(self, message):
        super(ExistingRootError, self).__init__(message)


class MultipleRootsError(Exception):
    def __init__(self, message):
        super(MultipleRootsError, self).__init__(message)
