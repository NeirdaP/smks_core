from enum import Enum

from smks_core.src.maya.nodes.enums import MayaNode
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


class MayaDgType(MayaNode):
    """
    Enum for all Maya Dependency Graph Node Types available
    """
    # Tags
    CONTROLLER = 'controller'
    # Graph Nodes
    SET_RANGE = 'setRange'
    MULTIPLY_DIVIDE = 'multiplyDivide'
    ADD_DOUBLE_LINEAR = 'addDoubleLinear'
    MULT_DOUBLE_LINEAR = 'multDoubleLinear'
    NON_LINEAR = 'nonLinear'
    DISTANCE_BETWEEN = 'distanceBetween'
    BLEND_COLORS = 'blendColors'
    PLUS_MINUS_AVERAGE = 'plusMinusAverage'
    POINT_ON_CURVE_INFO = 'pointOnCurveInfo'
    POINT_ON_SURFACE_INFO = 'pointOnSurfaceInfo'
    CLOSEST_POINT_ON_MESH = 'closestPointOnMesh'
    CLOSEST_POINT_ON_SURFACE = 'closestPointOnSurface'
    CURVE_INFO = 'curveInfo'
    RAMP = 'ramp'
    PLACED_2D_TEXTURE = 'place2dTexture'
    MAKE_NURB_CIRCLE = 'makeNurbCircle'
    MAKE_NURB_SPHERE = 'makeNurbSphere'
    BLENDSHAPE = 'blendShape'
    BEND = 'bend'
    WAVE = 'wave'
    SQUASH = 'squash'
    LOFT = 'loft'
    LATTICE = 'lattice'
    REVERSE = 'reverse'
    SET = 'set'
    ARC_LENGTH_DIMENSION = 'arcLengthDimension'
    CONDITION = 'condition'
    CURVE_FROM_MESH = 'curveFromMeshEdge'
    CURVE_FROM_SURFACE_ISO = 'curveFromSurfaceIso'
    REVERSE_CURVE = 'reverseCurve'
    REBUILD_CURVE = 'rebuildCurve'
    REVERSE_SURFACE = 'reverseSurface'
    REMAP_VALUE = 'remapValue'
    SHADING_ENGINE = 'shadingEngine'
    SKIN_CLUSTER = 'skinCluster'
    COMPOSE_MATRIX = 'composeMatrix'
    DECOMPOSE_MATRIX = 'decomposeMatrix'
    BLEND_MATRIX = 'blendMatrix'
    OBJECT_SET = 'objectSet'
    NURBS_TESSELATE = 'nurbsTessellate'
    REFERENCE = 'reference'


class RigDagType(Enum):
    """
    Enum class of Rig Element labels such as controller, guide, frame or pole
    vector
    """
    # region Transforms
    TRANSFORM = MayaXform.TRANSFORM.value
    GROUP = 'group'
    NULL = 'null'
    # endregion
    # region Nurbs Curves
    NURBS_CURVE = MayaShapeType.NURBS_CURVE.value
    CONTROLLER = MayaDgType.CONTROLLER.value
    SYS_CONTROLLER = 'sys_controller'
    GUIDE_LOCK = 'guide_lock'
    PRESET_CURVE = 'preset_curve'
    FRAME = 'frame'
    # endregion
    # region Joints
    JOINT = MayaXform.JOINT.value
    BASE_JOINT = 'base_joint'
    FK_JOINT = 'fk_joint'
    IK_JOINT = 'ik_joint'
    SKIN_JOINT = 'skin_joint'
    # endregion
    # region Locators
    LOCATOR = MayaShapeType.LOCATOR.value
    POLE_VECTOR = 'pole_vector'
    RIVET = 'rivet'
    # endregion
    # region Nurbs Surfaces
    GUIDE = 'guide'
    EYE_GUIDE = 'eye_guide'
    # endregion
    # region Meshes
    INPUT_BS = 'input_bs'
    OUTPUT_BS = 'output_bs'
    SKIN_PROXY = 'skin_proxy'
    SYSTEM_MSH = 'system_msh'
    # endregion
    # region Pymonk
    LIMB = 'limb'
    # endregion

    # unused?
    LOC_UP = 'loc_up'


class RigDgType(Enum):
    BLEND_SHAPE_NODE = 'blendShape_node'
    # external plugins
    BCS_NODE = 'bcs_node'
