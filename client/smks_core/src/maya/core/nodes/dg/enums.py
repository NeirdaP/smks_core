from enum import Enum

from smks_core.src.maya.core.nodes.dg.deformers.enums import (
    MayaDeformerType, MayaPlugInDeformerType)
from smks_core.src.maya.core.nodes.enums import MayaNode


class MayaDgType(MayaNode):
    """
    Enum for all Maya Dependency Graph Node Types available
    """
    # Tags
    CONTROLLER_TAG = 'controller'
    # Graph Nodes
    SET_RANGE = 'setRange'
    MULTIPLY_DIVIDE = 'multiplyDivide'
    ADD_DOUBLE_LINEAR = 'addDoubleLinear'
    MULT_DOUBLE_LINEAR = 'multDoubleLinear'
    NON_LINEAR = 'nonLinear'
    DISTANCE_BETWEEN = 'distanceBetween'
    DISPLAY_LAYER = "displayLayer"
    BLEND_COLORS = 'blendColors'
    PLUS_MINUS_AVERAGE = 'plusMinusAverage'
    POINT_ON_CURVE_INFO = 'pointOnCurveInfo'
    POINT_ON_SURFACE_INFO = 'pointOnSurfaceInfo'
    CLOSEST_POINT_ON_MESH = 'closestPointOnMesh'
    CLOSEST_POINT_ON_SURFACE = 'closestPointOnSurface'
    CURVE_INFO = 'curveInfo'
    RAMP = 'ramp'
    PLACE_2D_TEXTURE = 'place2dTexture'
    MAKE_NURB_CIRCLE = 'makeNurbCircle'
    MAKE_NURB_SPHERE = 'makeNurbSphere'

    MULT_MATRIX = "multMatrix"

    BLENDSHAPE = MayaDeformerType.BLENDSHAPE.value
    BEND = MayaDeformerType.BEND.value
    WAVE = MayaDeformerType.WAVE.value
    SQUASH = MayaDeformerType.SQUASH.value
    SKIN_CLUSTER = MayaDeformerType.SKIN_CLUSTER.value
    LATTICE = MayaDeformerType.LATTICE.value
    FLARE = MayaDeformerType.FLARE.value

    LOFT = 'loft'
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

    COMPOSE_MATRIX = 'composeMatrix'
    DECOMPOSE_MATRIX = 'decomposeMatrix'
    BLEND_MATRIX = 'blendMatrix'
    PICK_MATRIX = 'pickMatrix'
    OBJECT_SET = 'objectSet'
    NURBS_TESSELATE = 'nurbsTessellate'
    REFERENCE = 'reference'

    MOTION_PATH = "motionPath"

    LAMBERT = "lambert"


class RigDgType(Enum):
    BLEND_SHAPE_NODE = MayaDeformerType.BLENDSHAPE.value
    TARGET = "target"
    # external plugins
    BCS_NODE = MayaPlugInDeformerType.BCS.value


class ShaderType(Enum):
    ANISOTROPIC = 'anisotropic'
    LAMBERT = 'lambert'
    BLINN = 'blinn'
    PHONG = 'phong'
    PHONG_E = 'phongE'
    SURFACE_SHADER = 'surfaceShader'
    LAYERED_SHADER = 'layeredShader'
    RAMP_SHADER = 'rampShader'


class MultiplyDivideOperation(Enum):
    NO_OPERATION = 0
    MULTIPLY = 1
    DIVIDE = 2
    POWER = 3


class PlusMinusAverageOperation(Enum):
    NO_OPERATION = 0
    SUM = 1
    SUBTRACT = 2
    AVERAGE = 3


class OutsideLattice(Enum):
    INSIDE = 0
    ALL = 1
    FALLOFF = 2
