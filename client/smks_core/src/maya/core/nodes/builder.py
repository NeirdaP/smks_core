from maya import cmds

from smks_core.src.maya.core.nodes.attributes.connections import \
    connect_attributes
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform
from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.core.nodes.dag.enums import RigDagType
from smks_core.src.maya.core.nodes.rigging.tools import get_transform_type
from smks_core.src.smks_utils.linguistics.naming_conventions import SideName
from smks_core.src.maya.core.nodes.enums import MayaNode


def get_maya_item_type(item_type: MayaNode | RigDagType):
    """
    Function that converts custom item_type (MayaNode, RigDagType) into a maya
    compatible node type string ('transform', 'joint').
    """
    if isinstance(item_type, RigDagType):
        item_type = get_transform_type(item_type)
    return item_type.value


def create_node(
        item_type: MayaNode | RigDagType | MayaDgType,
        core_name: str,
        side: SideName=None,
        extra_part=None,
        parent=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> str:
    node_name = naming_convention.get_name(core_name, item_type, side=side,
                                           extra_part=extra_part)
    
    
    maya_item_type = get_maya_item_type(item_type)
    node = cmds.createNode(maya_item_type, name=node_name, parent=parent)
    assert isinstance(node, str), f'Expected str, got: {node=}'
    return node


def create_locator(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(RigDagType.LOCATOR,  # create a transform node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    shape = create_node(MayaShapeType.LOCATOR,  # add a locator shape
                        f"{core_name}Shape",
                        parent=transform)
    return transform


def create_transform(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(MayaXform.TRANSFORM,  # create a transform node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    return transform


def create_joint(
        core_name: str,
        parent: str=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    transform = create_node(MayaXform.JOINT,  # create a joint node
                            core_name,
                            parent=parent,
                            naming_convention=naming_convention)
    return transform


def create_point_on_curve_info(core_name: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION)\
        -> str:
    return create_node(MayaDgType.POINT_ON_CURVE_INFO, core_name,
                       naming_convention=naming_convention)


def create_distance_between(core_name: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION)\
        -> str:
    return create_node(MayaDgType.DISTANCE_BETWEEN, core_name,
                       naming_convention=naming_convention)


def get_distance_between_locators_attribute(locator_shape_a: str,
                                            locator_shape_b: str,
                                            core_name: str) -> str:
    """

    Args:
        locator_shape_a:
        locator_shape_b:
        core_name:

    Returns:

    """
    db = create_distance_between(core_name)
    connect_attributes(f"{locator_shape_a}.worldPosition[0]", f"{db}.point1")
    connect_attributes(f"{locator_shape_b}.worldPosition[0]", f"{db}.point2")
    return f"{db}.distance"
