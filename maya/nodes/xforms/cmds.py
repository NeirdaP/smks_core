from typing import List, Tuple

from maya import cmds, cmds as mc

from smks_core.logging import LOGGER
from smks_core.maya.nodes.xforms.enums import MayaXform
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.python.math_tools import get_symmetric_value

TRANSFORM_TYPES = [MayaXform.TRANSFORM, MayaXform.JOINT]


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
    check_maya()

    get_symmetric_value(get_world_position(item), mirror_vector)
    return [iwp * mir - pwp
            for iwp, pwp, mir in zip(get_world_position(item),
                                     get_world_position(parent),
                                     mirror_vector)]
