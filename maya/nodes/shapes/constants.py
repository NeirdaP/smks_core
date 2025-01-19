from pymel import core as pm

from smks_core.maya.pymel.virtual_instances.get import get_pm_types
from smks_core.maya.nodes.shapes.enums import MayaShape


DEFAULT_MAYA_SHAPE_SUFFIX = 'Shape'
COMPONENT_NAMES = {'mesh': 'vtx[*]', 'lattice': 'pt[*][*][*]',
                   'nurbsCurve': 'cv[*]', 'nurbsSurface': 'cv[*][*]',
                   'bezierCurve': 'cv[*]'}

DEFAULT_LINE_WIDTH = -1

DEFORMABLE_TYPES = (MayaShape.NURBS_CURVE, MayaShape.NURBS_SURFACE,
                    MayaShape.MESH, MayaShape.LATTICE)

PM_COMPONENT_TYPES = tuple([pm.MeshFace, pm.MeshVertex, pm.MeshEdge,
                            pm.NurbsCurveCV, pm.NurbsSurfaceCV,
                            pm.LatticePoint])
PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)

SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend([MayaShape.LOCATOR, MayaShape.CAMERA])

PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
