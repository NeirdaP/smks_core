from enum import Enum

from smks_core.src.maya.core.nodes.enums import MayaNode


class MayaShapeType(MayaNode):
    NURBS_CURVE: str = 'nurbsCurve'
    NURBS_SURFACE: str = 'nurbsSurface'
    MESH: str = 'mesh'
    LATTICE: str = 'lattice'
    LOCATOR: str = 'locator'
    CAMERA: str = 'camera'
    FOLLICLE: str = 'follicle'
    DEFORM_SQUASH: str = 'deformSquash'
    DEFORM_BEND: str = 'deformBend'


class MayaFilterExpand(Enum):
    HANDLE = 0
    NURBS_CURVES = 9
    NURBS_SURFACES = 10
    NURBS_CURVES_ON_SURFACE = 11
    POLYGON = 12
    LOCATOR_XYZ = 22
    ORIENTATION_LOCATOR = 23
    LOCATOR_UV = 24
    CONTROL_VERTICES = 28  # CVs
    EDIT_POINTS = 30
    POLYGON_VERTICES = 31
    POLYGON_EDGES = 32
    POLYGON_FACE = 34
    POLYGON_UVS = 35
    SUBDIVISION_MESH_POINTS = 36
    SUBDIVISION_MESH_EDGES = 37
    SUBDIVISION_MESH_FACES = 38
    CURVE_PARAMETER_POINTS = 39
    CURVE_KNOT = 40
    SURFACE_PARAMETER_POINTS = 41
    SURFACE_KNOT = 42
    SURFACE_RANGE = 43
    TRIM_SURFACE_EDGE = 44
    SURFACE_ISOPARMS = 45
    LATTICE_POINTS = 46
    PARTICLES = 47
    SCALE_PIVOTS = 49
    ROTATE_PIVOTS = 50
    SELECT_HANDLES = 51
    SUBDIVISION_SURFACE = 68
    POLYGON_VERTEX_FACE = 70
    NURBS_SURFACE_FACE = 72
    SUBDIVISION_MESH_UVS = 73


class SampleSpaceEnum:
    WORLD = 0
    LOCAL = 1
    UV = 3
    COMPONENT = 4
    TOPOLOGY = 5
