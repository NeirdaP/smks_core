from typing import List

from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.nodes.types.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.linguistics.english.morphology.plural import plural


def check_maya_type(node: str, expected_node_types: List[MayaDgType]):
    """
    Args:
        node: Maya node name
        expected_node_types: list of expected Maya node types.

    Raises:
        MayaNodeTypeError: if node is not of node_type
    """
    node_type = cmds.objectType(f'{node}')
    LOGGER.info(f'node: {node} (object_type: {node_type})')
    if node_type not in expected_node_types:
        raise MayaNodeTypeError(f'Expected {expected_node_types}, got: '
                                f'{node} of type: {node_type}.')


def check_maya_transform(node: str):

    """
    Args:
        node: Maya node name

    Raises:
        MayaNodeTypeError: if node is not a transform
    """
    check_maya_type(node, TRANSFORM_TYPES)


def check_maya_geometry_transform(node: str):
    """
    Args:
        node: Maya node name

    Raises:
        MayaNodeTypeError: if node is not a geometry transform.
    """
    check_maya_transform(node)
    shapes = cmds.listRelatives(node, shapes=True, c=True)
    if not shapes:
        raise MayaNodeTypeError(f'node {node} has not shape and cannot be a '
                                f'geometry.')


def is_null(node: str):
    """
    Args:
        node:

    Returns:

    Raises:
        MayaNodeTypeError: if item is not of type Transform.
        AssertionError: if item has shape relatives.

    """
    check_maya_transform(node)
    shapes = cmds.listRelatives(node, shapes=True, c=True)
    if shapes:
        raise MayaNodeTypeError(
                f'Expected a shapeless null, got: {node}, with {len(shapes)} '
                f'shape{plural(shapes)}: {shapes}.')
