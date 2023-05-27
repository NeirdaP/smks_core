class PymonkException(Exception):
    def __init__(self, message):
        super(PymonkException, self).__init__(message)


class ExistingRootError(PymonkException):
    def __init__(self, message):
        super(ExistingRootError, self).__init__(message)


class MissingRootError(PymonkException):
    def __init__(self, message):
        super(MissingRootError, self).__init__(message)


class MultipleRootsError(PymonkException):
    def __init__(self, message):
        super(MultipleRootsError, self).__init__(message)


class ParentingError(PymonkException):
    def __init__(self, message):
        super(ParentingError, self).__init__(message)


class MultipleChildrenLimbsError(PymonkException):
    def __init__(self, message):
        super(MultipleChildrenLimbsError, self).__init__(message)


class NoMirrorLimbError(PymonkException):
    def __init__(self, message):
        super(NoMirrorLimbError, self).__init__(message)


class NotDeletedError(PymonkException):
    def __init__(self, message):
        super(NotDeletedError, self).__init__(message)


class MissingRootGuidesError(PymonkException):
    def __init__(self, message):
        super(MissingRootGuidesError, self).__init__(message)


class ExistingGuidesError(PymonkException):
    def __init__(self, message):
        super(ExistingGuidesError, self).__init__(message)


class ExistingModError(PymonkException):
    def __init__(self, message):
        super(ExistingModError, self).__init__(message)


class SegmentsError(PymonkException):
    def __init__(self, message):
        super(SegmentsError, self).__init__(message)


class ExistingRigError(PymonkException):
    def __init__(self, message):
        super(ExistingRigError, self).__init__(message)


class NoGuidesError(PymonkException):
    def __init__(self, message):
        super(NoGuidesError, self).__init__(message)


class GuidesMismatchError(PymonkException):
    def __init__(self, message):
        super(GuidesMismatchError, self).__init__(message)


class TipGuideError(PymonkException):
    def __init__(self, message):
        super(TipGuideError, self).__init__(message)


class JointChainTooShortError(PymonkException):
    def __init__(self, message):
        super(JointChainTooShortError, self).__init__(message)


class TipGuideError(PymonkException):
    def __init__(self, message):
        super(TipGuideError, self).__init__(message)


class UpGuideError(PymonkException):
    def __init__(self, message):
        super(UpGuideError, self).__init__(message)


class MissingGuideParentError(PymonkException):
    def __init__(self, message):
        super(MissingGuideParentError, self).__init__(message)


class MirrorPymelLimbError(PymonkException):
    def __init__(self, message):
        super(MirrorPymelLimbError, self).__init__(message)


class ExistingTipJointError(PymonkException):
    def __init__(self, message):
        super(ExistingTipJointError, self).__init__(message)


class ExistingGlobalGroupError(PymonkException):
    def __init__(self, message):
        super(ExistingGlobalGroupError, self).__init__(message)


class SolePlacementError(PymonkException):
    def __init__(self, message):
        super(SolePlacementError, self).__init__(message)


class FollowerError(PymonkException):
    def __init__(self, message):
        super(FollowerError, self).__init__(message)


class SpaceSwitchCompatibilityError(PymonkException):
    def __init__(self, message):
        super(SpaceSwitchCompatibilityError, self).__init__(message)


class LimbTypeError(PymonkException):
    def __init__(self, message):
        super(LimbTypeError, self).__init__(message)


class ShapePresetError(PymonkException):
    def __init__(self, message):
        super(ShapePresetError, self).__init__(message)


class ShapeTypeError(PymonkException):
    def __init__(self, message):
        super(ShapeTypeError, self).__init__(message)
