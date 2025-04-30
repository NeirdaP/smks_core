from smks_core.src.pymonk.core.exceptions.limb_models import (
    LimbModelMultiAttributeError)
from smks_core.src.pymonk.core.exceptions import PymonkException


class ExistingGuidesError(PymonkException): pass


class NoGuidesError(PymonkException): pass


class GuidesMismatchError(PymonkException): pass


class SpecialGuideError(LimbModelMultiAttributeError): pass


class NoGuidesJointsError(PymonkException): pass


class BaseGuideError(SpecialGuideError): pass


class TipGuideError(SpecialGuideError): pass


class UpGuideError(SpecialGuideError): pass


class BaseGuideJointError(SpecialGuideError): pass


class MissingGuideParentError(PymonkException): pass


class MissingTipGuideError(PymonkException): pass
