from pymel import core as pm

from smks_core.src.maya.pymel.virtual_instances.get import get_pm_types
from smks_core.src.maya.nodes.dag.shapes.enums import (MayaShapeType,
                                                       MayaFilterExpand)

DEFAULT_MAYA_SHAPE_SUFFIX = 'Shape'

COMPONENT_NAMES = {MayaShapeType.MESH.value: 'vtx[*]',
                   MayaShapeType.LATTICE.value: 'pt[*][*][*]',
                   MayaShapeType.NURBS_CURVE.value: 'cv[*]',
                   MayaShapeType.NURBS_SURFACE.value: 'cv[*][*]',
                   'bezierCurve': 'cv[*]'}

DEFAULT_LINE_WIDTH = -1

DEFORMABLE_TYPES = (MayaShapeType.NURBS_CURVE.value,
                    MayaShapeType.NURBS_SURFACE.value,
                    MayaShapeType.MESH.value,
                    MayaShapeType.LATTICE.value)


PM_COMPONENT_TYPES = tuple([pm.MeshFace, pm.MeshVertex, pm.MeshEdge,
                            pm.NurbsCurveCV, pm.NurbsSurfaceCV,
                            pm.LatticePoint])


COMPONENT_FILTERS = tuple([MayaFilterExpand.CONTROL_VERTICES,
                           MayaFilterExpand.EDIT_POINTS,
                           MayaFilterExpand.POLYGON_VERTICES,
                           MayaFilterExpand.POLYGON_EDGES,
                           MayaFilterExpand.POLYGON_FACE,
                           MayaFilterExpand.LATTICE_POINTS])
COMPONENT_FILTERS_AS_INTS = tuple(_.value for _ in COMPONENT_FILTERS)


PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)

TYPED_SHAPE_TYPES = tuple(_ for _ in MayaShapeType)
TYPED_OPTIONAL_SHAPE_TYPES = (None, ) + TYPED_SHAPE_TYPES

SHAPE_TYPES = tuple(_.value for _ in TYPED_SHAPE_TYPES)
OPTIONAL_SHAPE_TYPES = ('none', ) + SHAPE_TYPES

PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
