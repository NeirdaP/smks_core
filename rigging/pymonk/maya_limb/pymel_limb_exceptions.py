class ExistingRootError(Exception):
    def __init__(self, message):
        super(ExistingRootError, self).__init__(message)


class MultipleRootsError(Exception):
    def __init__(self, message):
        super(MultipleRootsError, self).__init__(message)


class MultipleChildrenLimbsError(Exception):
    def __init__(self, message):
        super(MultipleChildrenLimbsError, self).__init__(message)
