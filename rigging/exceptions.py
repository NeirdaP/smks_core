from smks_core.utils.maya.exceptions import SupaException


class MayaVersionError(SupaException):
    pass


class TransformError(SupaException):
    pass


class InputError(SupaException):
    pass


class HistoryError(SupaException):
    pass


class HierarchyError(SupaException):
    pass


class ResetAttrTypeError(SupaException):
    pass


#  __        __   __             __   __             ___
# / _` |    /  \ |__)  /\  |    /__` /  `  /\  |    |__
# \__> |___ \__/ |__) /~~\ |___ .__/ \__, /~~\ |___ |___
class GlobalScaleError(SupaException):
    pass


class MissingResetAttributeError(SupaException):
    pass


class MatrixSpaceError(SupaException):
    pass


class SnapTargetError(SupaException):
    def __init__(self, snap_targets):
        message = 'Some snap targets are missing:\n'
        for item, snap_target in snap_targets:
            message += f'{item} -> {snap_target}\n'
        super(SnapTargetError, self).__init__(message)
