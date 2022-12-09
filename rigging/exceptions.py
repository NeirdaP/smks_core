

class MayaVersionError(Exception):
    def __init__(self, message):
        super(MayaVersionError, self).__init__(message)


class TransformError(Exception):
    def __init__(self, message):
        super(TransformError, self).__init__(message)


class InputError(Exception):
    def __init__(self, message):
        super(InputError, self).__init__(message)


class HistoryError(Exception):
    def __init__(self, message):
        super(HistoryError, self).__init__(message)


class HierarchyError(Exception):
    def __init__(self, message):
        super(HierarchyError, self).__init__(message)


class ResetAttrTypeError(Exception):
    def __init__(self, message):
        super(ResetAttrTypeError, self).__init__(message)


#  __        __   __             __   __             ___
# / _` |    /  \ |__)  /\  |    /__` /  `  /\  |    |__
# \__> |___ \__/ |__) /~~\ |___ .__/ \__, /~~\ |___ |___
class GlobalScaleError(Exception):
    def __init__(self, message):
        super(GlobalScaleError, self).__init__(message)


class MissingResetAttributeError(Exception):
    def __init__(self, message):
        super(MissingResetAttributeError, self).__init__(message)


class MatrixSpaceError(Exception):
    def __init__(self, message):
        super(MatrixSpaceError, self).__init__(message)


class SnapTargetError(Exception):
    def __init__(self, snap_targets):
        message = 'Some snap targets are missing:\n'
        for item, snap_target in snap_targets:
            message += '{} -> {}\n'.format(item, snap_target)
        super(SnapTargetError, self).__init__(message)
