from smks_core.maya.deformers.skin_clusters.enums import (SurfaceAssociation,
                                                          InfluenceAssociation)
from smks_core.maya.pymel.get import get_pm_types
from smks_core.maya.shapes import DEFORMABLE_TYPES
from smks_core.maya.xforms.cmds import TRANSFORM_TYPES
from smks_core.maya.xforms.pymel import PM_TRANSFORM_TYPES

SURFACE_ASSOCIATIONS = (SurfaceAssociation.CLOSEST_POINT,
                        SurfaceAssociation.RAY_CAST,
                        SurfaceAssociation.CLOSEST_COMPONENT)
INFLUENCE_ASSOCIATIONS = (None,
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
