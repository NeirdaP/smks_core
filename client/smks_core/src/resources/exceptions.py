from smks_core.src.exceptions import SupaException


class ResourcesError(SupaException): pass


class ResourcesRegistrationError(ResourcesError): pass


class MissingResourceError(ResourcesError): pass


class NoPairedIconError(SupaException): pass
