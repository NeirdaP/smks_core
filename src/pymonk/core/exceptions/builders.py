from smks_core.src.pymonk.core.exceptions import PymonkException


class UnregisteredBuilderError(PymonkException): pass


class NotDeletedError(PymonkException): pass


class ExistingModError(PymonkException): pass


class SegmentsError(PymonkException): pass


class GuidesOrderError(PymonkException): pass


class ExistingRigError(PymonkException): pass


class MissingFollowerError(PymonkException): pass


class JointChainTooShortError(PymonkException): pass


class MissingAnimError(PymonkException): pass


class PymonkSetException(PymonkException): pass


class NoLimbAnimSetError(PymonkSetException): pass


class NoAllSkinSetError(PymonkSetException): pass


class ExistingTipJointError(PymonkException): pass


class ExistingGlobalGroupError(PymonkException): pass


class SolePlacementError(PymonkException): pass


class SpaceSwitchCompatibilityError(PymonkException): pass


class EyeLocSelectionError(PymonkException): pass


class EditUvInactiveError(PymonkException): pass


class EditUvAlreadyActiveError(PymonkException): pass


class NoEyeMeshesError(PymonkException): pass


class BuilderError(PymonkException): pass


class ActorizeModeError(PymonkException): pass


class UndeclaredPipeControllerError(PymonkException): pass


class MissingSystemMshError(PymonkException): pass


class MissingBendExtremeAnimNullError(PymonkException): pass


class MultipleConnectionsError(PymonkException): pass


class NoIkParentError(PymonkException): pass


class NoStretchyParentError(PymonkException): pass


class TooManyIkParentsError(PymonkException): pass


class MirrorLimbError(PymonkException): pass


class UnexpectedChildError(PymonkException): pass
