# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.maths import (Vector3, similar_float_lists,
                                            MIRROR_VECTOR,
                                            get_mirror_local_position)
from smks_core.src.smks_utils.python import check_type

# Local Relative Imports
from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY


def check_item_matrix(item: str, ref_matrix: list[float]) -> True:
    """
    Check that given item's world matrix is equal to ref_matrix.
    Args:
        item: item to check.
        ref_matrix: list of 16 float values.

    Returns:
        True if item's world space matrix is identical to ref_matrix.

    Raises:
        ValueError: if some values are not identical between item's
        world matrix and ref_matrix.

    """
    bend_anim_matrix = cmds.xform(item, q=True, ws=True, matrix=True)
    if not similar_float_lists(bend_anim_matrix, ref_matrix):
        raise ValueError(f'Expected matrix:\n{ref_matrix}\nfor new '
                         f'bend_anim {item}, got:\n'
                         f'{bend_anim_matrix}')
    return True


def get_matrix_from_position(position, base_matrix=tuple(MAYA_IDENTITY)):
    if not len(position) == 3:
        raise ValueError(f'Expected a 3 dimensional vector position, got: '
                         f'{position} of type: {type(position)}.')
    matrix = list(base_matrix)
    matrix[12:15] = position
    length = len(matrix)
    if length != 16:
        raise RuntimeError(f'matrix had invalid size {length}')
    return matrix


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
    # return pos_a.distance_to(pos_b)
    return (pos_a - pos_b).magnitude()


def get_item_position(item):
    if len(cmds.ls(item, fl=True)) != 1:
        raise RuntimeError('Please provide only a single item')
    return cmds.xform(item, q=True, ws=True, t=True)


def set_world_matrix(transform_name: str, matrix: list[float]):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        matrix: list of 16 floats that represents a matrix.
    """
    cmds.xform(transform_name, ws=True, matrix=matrix)


def set_world_position(transform_name: str, position: Vector3):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        position: vector 3.
    """
    cmds.xform(transform_name, ws=True, translation=position)


def update_matrix_position(origin_matrix, new_position):
    assert len(new_position) == 3, f'Expected a 3 dimensional vector position,'\
                                   f' got: {new_position} of type: ' \
                                   f'{type(new_position)}.'
    length = len(origin_matrix)
    assert length == 16, f'Expected a 16 components matrix, got: {length}.'

    output_matrix = list(origin_matrix)
    output_matrix[12:15] = new_position

    length = len(output_matrix)
    assert length == 16, f'Invalid output_matrix size: {length}.'
    return output_matrix


def get_all_transforms():
    """
    Get all transforms

    :return: a list of all scene transform nodes
    :rtype: List
    """
    return cmds.ls(type='transform')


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


def get_mirror_position(item: str, parent: str,
                        mirror_vector: Vector3=MIRROR_VECTOR) -> Vector3:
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
    # check_maya_()  # TODO - check maya node type
    return get_mirror_local_position(get_world_position(item), mirror_vector,
                                     get_world_position(parent))


def check_joint_rotations_are_null(maya_transform: str):
    """

    Args:
        maya_transform:

    Raises:
        ValueError: if local rotations are not 0, 0, 0.

    """
    # value = cmds.getAttr(f'{maya_transform}.r')
    orientation = get_local_orientation(maya_transform)
    expected = (0,) * 3
    if not tuple(orientation) == expected:
        raise ValueError(f'Expected orientation: {expected} from '
                         f'maya_transform: {maya_transform}, got: '
                         f'{orientation}.')


def reset_xform(maya_transform: str, t=True, r=True, s=True):
    check_type(maya_transform, str, 'maya_transform')
    cmds.makeIdentity(maya_transform, t=t, r=r, s=s, apply=True)
