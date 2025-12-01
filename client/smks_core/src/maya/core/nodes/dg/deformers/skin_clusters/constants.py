# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.dag.shapes.constants import DEFORMABLE_TYPES
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.enums import (
    InfluenceAssociation, SurfaceAssociation)


SURFACE_ASSOCIATIONS = (SurfaceAssociation.CLOSEST_POINT,
                        SurfaceAssociation.RAY_CAST,
                        SurfaceAssociation.CLOSEST_COMPONENT)

OPTIONAL_INFLUENCE_ASSOCIATIONS = (None,
                                   InfluenceAssociation.CLOSEST_JOINT,
                                   InfluenceAssociation.CLOSEST_BONE,
                                   InfluenceAssociation.LABEL,
                                   InfluenceAssociation.NAME,
                                   InfluenceAssociation.ONE_TO_ONE)

SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')
