"""Semantic grouping for pure data related objects."""

# Relative Imports
from .core.defaults import DEFAULT_WORLD_UP_AXIS
from .core.enums import MayaColorName, RigMode
from .core.nodes.attributes import NewAttributeSettings
from .core.nodes.attributes.attribute_types import MessageAttr, StringAttr
from .core.nodes.attributes.enums import (RotateOrder, MayaAttributeType,
                                          CustomMayaAttributeType)
from .core.nodes.attributes.new_attribute_settings_utils import (
    normalize_attribute)
from .core.nodes.constants import DEFAULT_NODES
from .core.nodes.constraints.enums import WorldUpType
from .core.nodes.dag.constants import MAYA_IDENTITY, DEFAULT_SCALE
from .core.nodes.dag.shapes.enums import MayaShapeType
from .core.nodes.dag.shapes.nurbs_curves.presets import ShapePreset
from .core.nodes.dag.transforms.enums import MayaXform, JointDisplayModes
from .core.nodes.dg import MayaDgType, RigDgType
from .core.nodes.dg.deformers.skin_clusters.config import MirrorTuple
from .core.nodes.dg.deformers.skin_clusters.constants import (
    OPTIONAL_INFLUENCE_ASSOCIATIONS)
from .core.nodes.dg.deformers.skin_clusters.enums import (SurfaceAssociation,
                                                          InfluenceAssociation,
                                                          SkinClusterArg)
from .core.nodes.dg.enums import (MultiplyDivideOperation,
                                  PlusMinusAverageOperation, OutsideLattice)
from .core.nodes.dg.operation_nodes import get_node_type_from_operation
from .core.nodes.enums import MayaNode
from .core.nodes.rigging_enums import RigDagType
from .naming_conventions import MayaNamingConvention

__all__ = [
    "DEFAULT_NODES",
    "DEFAULT_SCALE",
    "DEFAULT_WORLD_UP_AXIS",
    "MultiplyDivideOperation",
    "PlusMinusAverageOperation",
    "get_node_type_from_operation",
    "InfluenceAssociation",
    "JointDisplayModes",
    "MayaAttributeType",
    "MayaColorName",
    "MayaDgType",
    "MAYA_IDENTITY",
    "MayaNamingConvention",
    "MayaNode",
    "MessageAttr",
    "StringAttr",
    "MayaShapeType",
    "MayaXform",
    "MirrorTuple",
    "normalize_attribute",
    "NewAttributeSettings",
    "CustomMayaAttributeType",
    "OPTIONAL_INFLUENCE_ASSOCIATIONS",
    "OutsideLattice",
    "RigDagType",
    "RigDgType",
    "RigMode",
    "RotateOrder",
    "ShapePreset",
    "SkinClusterArg",
    "SurfaceAssociation",
    "WorldUpType",
]
