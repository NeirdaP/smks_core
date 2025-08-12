# Core - Maya - Nodes
from smks_core.src.maya.nodes.dag.shapes.constants import DEFORMABLE_TYPES
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    InfluenceAssociation, SurfaceAssociation)
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES

# Core - Pymel
from smks_core.src.maya.pymel.virtual_instances.get import get_pm_types


SURFACE_ASSOCIATIONS = (SurfaceAssociation.CLOSEST_POINT,
                        SurfaceAssociation.RAY_CAST,
                        SurfaceAssociation.CLOSEST_COMPONENT)
OPTIONAL_INFLUENCE_ASSOCIATIONS = (None,
                                   InfluenceAssociation.CLOSEST_JOINT,
                                   InfluenceAssociation.CLOSEST_BONE,
                                   InfluenceAssociation.LABEL,
                                   InfluenceAssociation.NAME,
                                   InfluenceAssociation.ONE_TO_ONE)

ALL_TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)

SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')
PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
ALL_SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + list(PM_SKIN_SOURCE_TYPES)
