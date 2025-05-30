from smks_core.src.exceptions import SupaException


class LockedMayaAttributeError(SupaException): pass


class InfluenceOrderError(SupaException): pass


class SelectionOrderTrackingNotActiveError(SupaException): pass
