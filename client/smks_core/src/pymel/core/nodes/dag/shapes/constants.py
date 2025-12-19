from pymel import core as pm

from smks_core.src.maya.core.nodes.dag.shapes.constants import (DEFORMABLE_TYPES,
                                                                SHAPE_TYPES)

# Low Level Pymel Package (Safe to import)
from smks_core.src.pymel.core.virtual_instances.utils import get_pm_types

PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)
PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
PM_COMPONENT_TYPES = tuple([pm.MeshFace, pm.MeshVertex, pm.MeshEdge,
                            pm.NurbsCurveCV, pm.NurbsSurfaceCV,
                            pm.LatticePoint])
