from pymel import core as pm

from smks_core.src.maya.pymel.virtual_instances.get import get_pm_types
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType


DEFAULT_MAYA_SHAPE_SUFFIX = 'Shape'
COMPONENT_NAMES = {'mesh': 'vtx[*]', 'lattice': 'pt[*][*][*]',
                   'nurbsCurve': 'cv[*]', 'nurbsSurface': 'cv[*][*]',
                   'bezierCurve': 'cv[*]'}

DEFAULT_LINE_WIDTH = -1

DEFORMABLE_TYPES = (MayaShapeType.NURBS_CURVE.value,
                    MayaShapeType.NURBS_SURFACE.value,
                    MayaShapeType.MESH.value, MayaShapeType.LATTICE.value)


PM_COMPONENT_TYPES = tuple([pm.MeshFace, pm.MeshVertex, pm.MeshEdge,
                            pm.NurbsCurveCV, pm.NurbsSurfaceCV,
                            pm.LatticePoint])
PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)

SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend([MayaShapeType.LOCATOR, MayaShapeType.CAMERA])

PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
