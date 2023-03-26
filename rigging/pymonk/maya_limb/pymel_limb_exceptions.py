class ExistingRootError(Exception):
    def __init__(self, message):
        super(ExistingRootError, self).__init__(message)


class MissingRootError(Exception):
    def __init__(self, message):
        super(MissingRootError, self).__init__(message)


class MultipleRootsError(Exception):
    def __init__(self, message):
        super(MultipleRootsError, self).__init__(message)


class MultipleChildrenLimbsError(Exception):
    def __init__(self, message):
        super(MultipleChildrenLimbsError, self).__init__(message)


class NoMirrorLimbError(Exception):
    def __init__(self, message):
        super(NoMirrorLimbError, self).__init__(message)


class NotDeletedError(Exception):
    def __init__(self, message):
        super(NotDeletedError, self).__init__(message)


class MissingRootGuidesError(Exception):
    def __init__(self, message):
        super(MissingRootGuidesError, self).__init__(message)


class ExistingGuidesError(Exception):
    def __init__(self, message):
        super(ExistingGuidesError, self).__init__(message)


class ExistingModError(Exception):
    def __init__(self, message):
        super(ExistingModError, self).__init__(message)


class SegmentsError(Exception):
    def __init__(self, message):
        super(SegmentsError, self).__init__(message)


class ExistingRigError(Exception):
    def __init__(self, message):
        super(ExistingRigError, self).__init__(message)


class NoGuidesError(Exception):
    def __init__(self, message):
        super(NoGuidesError, self).__init__(message)


class GuidesMismatchError(Exception):
    def __init__(self, message):
        super(GuidesMismatchError, self).__init__(message)


class TipGuideError(Exception):
    def __init__(self, message):
        super(TipGuideError, self).__init__(message)


class UpGuideError(Exception):
    def __init__(self, message):
        super(UpGuideError, self).__init__(message)


class MissingGuideParentError(Exception):
    def __init__(self, message):
        super(MissingGuideParentError, self).__init__(message)


class MirrorPymelLimbError(Exception):
    def __init__(self, message):
        super(MirrorPymelLimbError, self).__init__(message)
