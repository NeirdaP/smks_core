from __future__ import annotations

# Maya
from typing import Iterable

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.python import check_type

# Local Relative Imports
from .scene_utils import ensure_node_exists, ensure_unique_node_name
from .dag.shapes.enums import MayaShapeType
from .dg.enums import MayaDgType
from .enums import MayaNode
from .exceptions import MayaNodeTypeError
from .dag.transforms.enums import MayaXform


def get_maya_type(maya_node: str) -> MayaXform | MayaShapeType | MayaDgType:
    check_type(maya_node, str, 'node')
    ensure_node_exists(maya_node)
    ensure_unique_node_name(maya_node)
    node_type = cmds.objectType(maya_node)
    for enum_type in (MayaXform, MayaShapeType, MayaDgType):
        try:
            return enum_type(node_type)
        except ValueError:
            pass
    raise TypeError(f'Unable to identify type from node: {maya_node}.')


def check_maya_type(node: str,
                    expected_node_types: list[MayaNode]=None):
    """
    Args:
        node: Maya node name
        expected_node_types: list of expected Maya node rigging.

    Returns:
        True

    Raises:
        MayaNodeTypeError: if node is not of node_type
    """
    if expected_node_types is None:
        expected_node_types = [MayaNode]

    maya_type = get_maya_type(node)

    for expected_type in expected_node_types:
        if maya_type is expected_type:
            return True
    raise MayaNodeTypeError(f'Expected {expected_node_types}, got: {node} of '
                            f'type: {maya_type}.')


def check_maya_transform(node: str):

    """
    Args:
        node: Maya node name

    Raises:
        MayaNodeTypeError: if node is not a transform
    """
    check_maya_type(node, [MayaXform.TRANSFORM, MayaXform.JOINT])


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


def normalize_types(item_type: str | MayaNode | Iterable[str | MayaNode]) -> list[str]:
    if isinstance(item_type, (str, MayaNode)):
        item_type = [item_type]

    return [
        t.value if isinstance(t, MayaNode) else t
        for t in item_type
    ]
