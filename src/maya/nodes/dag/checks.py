from maya import cmds

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.nodes.checks import check_maya_type
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.enums import MayaXform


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
