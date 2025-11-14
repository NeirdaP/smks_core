# Pymel
from pymel import core as pm

# Core - Maya
from smks_core.src.maya.nodes.dag.shapes.constants import (DEFORMABLE_TYPES,
                                                           SHAPE_TYPES)
from smks_core.src.maya.nodes.deformers.config import DEFORMER_TYPES
from smks_core.src.maya.nodes.deformers.skin_clusters.constants import (
    SKIN_SOURCE_TYPES)
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.rigging.constants import NON_RESETABLE_ATTRIBUTE_TYPES
from smks_core.src.maya.blendshapes import BLENDSHAPE_TYPES
from smks_core.src.maya.shaders import SHADER_TYPES

# Local Relative Imports
from .virtual_instances.constants import STR_TO_PYMEL_TYPE_DICT
from .virtual_instances.get import get_pm_types
from .nodes.dag.xforms import PM_TRANSFORM_TYPES


PM_NON_RESETABLE_ATTRIBUTE_TYPES = [STR_TO_PYMEL_TYPE_DICT.get(_)
                                    for _ in NON_RESETABLE_ATTRIBUTE_TYPES]
PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)
PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
PM_COMPONENT_TYPES = tuple([pm.MeshFace, pm.MeshVertex, pm.MeshEdge,
                            pm.NurbsCurveCV, pm.NurbsSurfaceCV,
                            pm.LatticePoint])
PM_SHADER_TYPES = get_pm_types(SHADER_TYPES)
PM_BLENDSHAPE_TYPES = get_pm_types(BLENDSHAPE_TYPES)
PM_DEFORMER_TYPES = get_pm_types(DEFORMER_TYPES)
PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
ALL_SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + list(PM_SKIN_SOURCE_TYPES)
ALL_TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)
