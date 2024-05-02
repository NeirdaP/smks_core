from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.maya.pymel_tools import get_pm_types
from smks_core.maya.shapes import DEFORMABLE_TYPES
from smks_core.maya.xforms import TRANSFORM_TYPES, PM_TRANSFORM_TYPES


class SurfaceAssociationsEnum:
    CLOSEST_POINT = "closestPoint"
    RAY_CAST = "rayCast"
    CLOSEST_COMPONENT = "closestComponent"


SURFACE_ASSOCIATIONS = (SurfaceAssociationsEnum.CLOSEST_POINT,
                        SurfaceAssociationsEnum.RAY_CAST,
                        SurfaceAssociationsEnum.CLOSEST_COMPONENT)


class InfluenceAssociationsEnum:
    CLOSEST_JOINT = "closestJoint"
    CLOSEST_BONE = "closestBone"
    LABEL = "label"
    NAME = "name"
    ONE_TO_ONE = "oneToOne"


INFLUENCE_ASSOCIATIONS = (None,
                          InfluenceAssociationsEnum.CLOSEST_JOINT,
                          InfluenceAssociationsEnum.CLOSEST_BONE,
                          InfluenceAssociationsEnum.LABEL,
                          InfluenceAssociationsEnum.NAME,
                          InfluenceAssociationsEnum.ONE_TO_ONE)

SKIN_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('skin')

ALL_TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)

SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')

PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
ALL_SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + list(PM_SKIN_SOURCE_TYPES)
