from smks_core.src.pymonk.core.exceptions import PymonkException



class LimbModelError(PymonkException): pass


class MissingLimbModelAttributeError(PymonkException): pass


class LimbModelMultiAttributeError(MissingLimbModelAttributeError): pass


class GlobalIndexError(PymonkException): pass


class TooManyLimbModelsError(PymonkException): pass


class NoMirrorLimbModelError(PymonkException): pass


class MirrorLimbModelAmountError(PymonkException): pass


class MayaLimbModelTypeError(PymonkException): pass


class MissingLimbModelError(PymonkException): pass


class MirrorLimbModelError(PymonkException): pass


class MayaLimbModelParentError(PymonkException): pass
