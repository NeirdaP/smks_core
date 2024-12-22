from smks_core.exceptions import SupaException


class PymonkException(SupaException): pass


class ExistingRootError(PymonkException): pass


class GlobalIndexError(PymonkException): pass


class MissingRootError(PymonkException): pass


class MultipleRootsError(PymonkException): pass


class RootTypeError(PymonkException): pass


class ParentingError(PymonkException): pass


class LimbCreationError(PymonkException): pass


class LimbSideError(PymonkException): pass


class MultipleChildrenLimbsError(PymonkException): pass


class NoMirrorLimbError(PymonkException): pass


class NoMirrorLimbModelError(PymonkException): pass


class MirrorLimbModelAmountError(PymonkException): pass


class NotDeletedError(PymonkException): pass


class ExistingGuidesError(PymonkException): pass


class ExistingModError(PymonkException): pass


class SegmentsError(PymonkException): pass


class ExistingRigError(PymonkException): pass


class MissingFollowerError(PymonkException): pass


class NoGuidesError(PymonkException): pass


class GuidesMismatchError(PymonkException): pass


class JointChainTooShortError(PymonkException): pass


class MissingGuideParentError(PymonkException): pass


class MissingTipGuideError(PymonkException): pass


class MissingAnimError(PymonkException): pass


class MirrorLimbModelError(PymonkException): pass


class PymonkSetException(PymonkException): pass


class MayaLimbModelParentError(PymonkException): pass


class TooManyLimbsError(PymonkException): pass


class NoLimbAnimSetError(PymonkSetException): pass


class NoAllSkinSetError(PymonkSetException): pass


class MissingLimbModelAttributeError(PymonkException):
    """
    Exception raised when a Maya attribute does not exist on a LimbModel.

    Attributes:
        message -- Explanation of the error.
    """
    pass


class LimbModelMultiAttributeError(MissingLimbModelAttributeError):
    """
    Exception raised when a Maya attribute on a LimbModel is used as a multi
    attribute but is not.

    Attributes:
        message -- Explanation of the error.
    """
    pass


class SpecialGuideError(LimbModelMultiAttributeError): pass


class NoGuidesJointsError(PymonkException): pass


class BaseGuideError(SpecialGuideError): pass


class TipGuideError(SpecialGuideError): pass


class UpGuideError(SpecialGuideError): pass


class BaseGuideJointError(SpecialGuideError): pass


class ExistingTipJointError(PymonkException): pass


class ExistingGlobalGroupError(PymonkException): pass


class SolePlacementError(PymonkException): pass


class FollowerError(PymonkException): pass


class FollowerCycleError(PymonkException): pass


class SpaceSwitchCompatibilityError(PymonkException): pass


class LimbTypeError(PymonkException): pass


class ShapePresetError(PymonkException): pass


class ShapeTypeError(PymonkException): pass


class NoShapeDataError(PymonkException): pass


class NodeOperationError(PymonkException): pass


class MayaLimbModelTypeError(SupaException): pass


class MissingLimbModelError(SupaException): pass


class EyeLocSelectionError(PymonkException): pass


class ModelError(PymonkException): pass


class EditUvInactiveError(PymonkException): pass


class EditUvAlreadyActiveError(PymonkException): pass


class MayaNodeTypeError(PymonkException): pass


class ReferencedGeometryError(PymonkException): pass


class NoEyeMeshesError(PymonkException): pass


class NoFootError(PymonkException): pass


class BuilderError(PymonkException): pass


class UnexpectedRigStructureError(PymonkException): pass


class ActorizeModeError(PymonkException): pass


class UndeclaredPipeControllerError(PymonkException): pass


class ExistingAssetStructureError(PymonkException): pass


class MissingBuildTypeAttributeError(PymonkException): pass
