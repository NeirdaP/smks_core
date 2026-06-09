from maya import cmds
from maya.api import OpenMaya as om

from smks_core.src.maya.core.nodes.attributes import set_attribute
from smks_core.src.smks_utils.logging import LOGGER
# Core - Utils
from smks_core.src.smks_utils.maths import (Vector3, MIRROR_VECTOR,
                                            get_mirror_local_position,
                                            compare_list_values)
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.constants import (RO_ATTR,
                                                                VISIBILITY_ATTR
                                                                )
from smks_core.src.maya.core.nodes.attributes.enums import RotateOrder


def reset_local_transform(node: str) -> None:
    sel = om.MSelectionList()
    sel.add(node)
    om.MFnTransform(sel.getDagPath(0)).setTransformation(
            om.MTransformationMatrix())


def set_transform_rotate_order(transform: str, rotate_order: RotateOrder):
    cmds.setAttr(f'{transform}.ro', rotate_order.value)


def get_transform_rotate_order(transform: str) -> RotateOrder:
    rotate_order_index = cmds.getAttr(f'{transform}.{RO_ATTR}')
    return RotateOrder(rotate_order_index)


def get_world_position(transform: str) -> Vector3:
    return Vector3(*cmds.xform(transform, q=True, ws=True, t=True))


def get_local_position(transform: str) -> Vector3:
    return Vector3(*cmds.xform(transform, q=True, os=True, t=True))


def get_local_orientation(transform: str) -> Vector3:
    return Vector3(*cmds.xform(transform, q=True, ws=False, ro=True))


def get_world_matrix(transform: str) -> list[float]:
    return cmds.xform(transform, q=True, ws=True, matrix=True)


def get_local_matrix(transform: str) -> list[float]:
    return cmds.xform(transform, q=True, ws=False, matrix=True)


def check_parent_matrix_is_identity(transform: str) -> bool:
    local_matrix = get_local_matrix(transform)
    world_matrix = get_world_matrix(transform)
    if not all(compare_list_values(local_matrix, world_matrix)):
        LOGGER.error(f"{transform}'s local matrix does not match world "
                     f"matrix:")
        for i, (local, world) in enumerate(zip(local_matrix, world_matrix)):
            LOGGER.error(f"{[i]} {local} - {world}")
        return False
    return True


def set_world_matrix(transform_name: str, matrix: list[float]):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        matrix: list of 16 floats that represents a matrix.
    """
    cmds.xform(transform_name, ws=True, matrix=matrix)


def set_offset_parent_matrix(transform_name: str, matrix: list[float]):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        matrix: list of 16 floats that represents a matrix.
    """
    set_attribute(transform_name, "offsetParentMatrix", matrix)


def set_world_position(transform_name: str, position: Vector3):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        position: vector 3.
    """
    cmds.xform(transform_name, ws=True, translation=position)


def set_world_rotation(transform_name: str, rotation: Vector3):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        rotation: vector 3.
    """
    cmds.xform(transform_name, ws=True, rotation=rotation)


def get_all_transforms():
    """
    Get all transforms

    :return: a list of all scene transform nodes
    :rtype: List
    """
    return cmds.ls(type='transform')


def get_distance_between_items(item_a: str, item_b: str):
    """
    Args:
        item_a: transform or shape component
        item_b: transform or shape component

    Returns:
        The float distance between item_a and item_b
    """
    pos_a = get_world_position(item_a)
    pos_b = get_world_position(item_b)
    return (pos_a - pos_b).magnitude()


def get_mirror_position(item: str, parent: str,
                        mirror_vector: Vector3 = MIRROR_VECTOR) -> Vector3:
    """
    Return a mirror position based on item's world position minus
    mirror_parent's world position, multiplied by mirror_direction
    Args:
        item:
        parent:
        mirror_vector: to be multiplied with x, y, z positions.

    Returns:
    """
    check_type(item, str, 'item')
    check_type(parent, str, 'parent')
    check_type(mirror_vector, Vector3, 'mirror_vector')
    return get_mirror_local_position(get_world_position(item), mirror_vector,
                                     get_world_position(parent))


def check_joint_rotations_are_null(maya_transform: str):
    """

    Args:
        maya_transform:

    Raises:
        ValueError: if local rotations are not 0, 0, 0.

    """
    orientation = get_local_orientation(maya_transform)
    expected = (0,) * 3
    if not tuple(orientation) == expected:
        raise ValueError(f'Expected orientation: {expected} from '
                         f'maya_transform: {maya_transform}, got: '
                         f'{orientation}.')


def reset_xform(maya_transform: str, t=True, r=True, s=True):
    check_type(maya_transform, str, 'maya_transform')
    cmds.makeIdentity(maya_transform, t=t, r=r, s=s, apply=True)


def set_transform_rotate_orders_display(transform: str):
    cmds.setAttr(f'{transform}.{RO_ATTR}', k=False, cb=True,
                 lock=False)


def set_transform_visibility_display(transform: str):
    cmds.setAttr(f'{transform}.{VISIBILITY_ATTR}', k=False, cb=True,
                 lock=False)


def set_rotate_orders_display(items: list[str] | tuple[str]):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    for item in items:
        set_transform_rotate_orders_display(item)
