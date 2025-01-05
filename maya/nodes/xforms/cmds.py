from typing import List

from maya import cmds, cmds as mc

from smks_core.logging import LOGGER
from smks_core.maya.nodes.xforms.enums import MayaXform

TRANSFORM_TYPES = (MayaXform.TRANSFORM, MayaXform.JOINT)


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


def get_world_position(transform: str):
    return cmds.xform(transform, q=True, ws=True, t=True)


def get_world_matrix(transform: str) -> List[float]:
    return cmds.xform(transform, q=True, ws=True, matrix=True)
