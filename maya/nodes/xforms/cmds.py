from typing import List, Tuple

from maya import cmds, cmds as mc

from smks_core.logging import LOGGER
from smks_core.maya.nodes.xforms.enums import MayaXform
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.python.math_tools import get_symmetric_value
from smks_core.python.object_types import check_type

TRANSFORM_TYPES = [MayaXform.TRANSFORM.value, MayaXform.JOINT.value]


def get_item_position(item):
    if len(cmds.ls(item, fl=True)) != 1:
        raise RuntimeError('Please provide only a single item')
    return cmds.xform(item, q=True, ws=True, t=True)


def set_world_matrix(transform_name: str, matrix: List[float]):
    """
    Args:
        transform_name: name of the transform node to apply the matrix to.
        matrix: list of 16 floats that represents a matrix.
    """
    LOGGER.info(f'Setting {transform_name} matrix {matrix} ...')
    cmds.xform(transform_name, ws=True, matrix=matrix)
    # pm.refresh()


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
    return mc.ls(type='transform')


def get_world_position(transform: str) -> Tuple[float, float, float]:
    return cmds.xform(transform, q=True, ws=True, t=True)


def get_local_orientation(transform: str) -> Tuple[float, float, float]:
    return cmds.xform(transform, q=True, ws=False, ro=True)


def get_world_matrix(transform: str) -> List[float]:
    return cmds.xform(transform, q=True, ws=True, matrix=True)


def get_mirror_position(
        item: str, parent: str,
        mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR) \
        -> Tuple[float, float, float]:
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
    check_type(mirror_vector, tuple, 'mirror_vector')

    # check_maya_()  # TODO - check maya node type

    get_symmetric_value(get_world_position(item), mirror_vector)
    position = [iwp * mir - pwp for iwp, pwp, mir
                in zip(get_world_position(item), get_world_position(parent),
                       mirror_vector)]
    if len(position) != 3:
        raise ValueError(f'Expected a 3 floats vector, got: {position}.')
    return position[0], position[1], position[2]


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

