# Standard Libraries
from typing import Union, Tuple, List

# Maya
from maya import cmds

# Pymel
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER

# Core - Maths
from smks_core.src.maths.tools import compare_list_values, similar_float_lists
from smks_core.src.maths.vectors.data_formats import Vector3

# Core - Maya
from smks_core.src.maya.bounding_boxes import (get_items_bounding_box,
                                               get_dimensions_from_b_box,
                                               get_max_bounding_size)
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.nodes.dag.hierarchy import get_transforms_recursive
from smks_core.src.maya.nodes.xforms.api.matrices import get_left_handed_matrix
from smks_core.src.maya.nodes.xforms.api.vectors import get_facing_ratios
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix


def copy_anim_xforms(original_anim: str, mirror_anim: str = None):
    original_matrix = cmds.xform(original_anim, q=True, ws=False, matrix=True)
    cmds.xform(mirror_anim, ws=False, matrix=original_matrix)


def mirror_center_anim(
        anim: str,
        mirror_t_vector: Union[Tuple[int], List[int]] = (-1, 1, 1),
        mirror_r_vector: Union[Tuple[int], List[int]] = (1, -1, -1)):
    """
    Args:
        anim:
        mirror_t_vector: vector to apply to translations (tuple)
        mirror_r_vector: vector to apply to rotations (tuple)
    """
    kwargs = {'objectSpace': True}
    for kwarg, vector in (('t', mirror_t_vector), ('ro', mirror_r_vector)):
        _kwargs = {kwarg: True}
        _kwargs.update(kwargs)
        value = cmds.xform(anim, q=True, **_kwargs)
        negative_value = [a * b for a, b in zip(value, vector)]
        _kwargs[kwarg] = negative_value
        cmds.xform(anim, **_kwargs)


def switch_anim_xforms(original_anim: str, mirror_anim: str=None):
    original_matrix = cmds.xform(original_anim, q=True, ws=False, matrix=True)
    mirror_matrix = cmds.xform(mirror_anim, q=True, ws=False, matrix=True)

    cmds.xform(original_anim, ws=False, matrix=mirror_matrix)
    cmds.xform(mirror_anim, ws=False, matrix=original_matrix)


def switch_anims_xforms(original_anims: List[str], mirror_anims: List[str]):
    anims_amount = len(original_anims)
    mirror_anims_amount = len(mirror_anims)
    if not mirror_anims_amount == anims_amount:
        raise ValueError(f'Expected the same amount of animation '
                         f'controllers on both sides, got: {anims_amount} '
                         f'original_anims and {mirror_anims_amount} '
                         f'mirror_anims.')
    for original, mirror in zip(original_anims, mirror_anims):
        switch_anim_xforms(original, mirror)


def flip_anim(
        anim, mirror_anim, mirror_t_vector: Vector3=MIRROR_VECTOR,
        mirror_r_vector=(1, -1, -1)):
    if not mirror_anim:
        LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
        return 0
    if anim == mirror_anim:
        mirror_center_anim(anim.name(),
                           mirror_t_vector=mirror_t_vector,
                           mirror_r_vector=mirror_r_vector)
        return 1
    else:
        switch_anim_xforms(anim, mirror_anim)
        return 1


def mirror_anim(anim, mirror_anim, mirror_t_vector: Vector3=MIRROR_VECTOR,
                mirror_r_vector=(1, -1, -1)):
    if not mirror_anim:
        LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
        return 0
    if anim == mirror_anim:
        # self.mirror_center_anim(anim, mirror_t_vector=mirror_t_vector,
        #                         mirror_r_vector=mirror_r_vector)
        return 0
    else:
        copy_anim_xforms(anim.name(), mirror_anim)
        return 1


def get_height_and_size_from_items(transforms) -> Tuple[float, float]:
    """
    Get the bounding box of given transform's center and return it's height,
    and bigget size
    Args:
        transforms:

    Returns:

    """
    items_recursive = get_transforms_recursive(tuple(transforms))
    bbox = get_items_bounding_box(tuple(items_recursive))
    dimensions = get_dimensions_from_b_box(tuple(bbox))
    height = bbox[4]  ## max Y
    ground_dimensions = dimensions[0], dimensions[2]
    size = get_max_bounding_size(ground_dimensions)
    return height, size


def compare_matrices(matrix1, matrix2):
    """
    Args:
        matrix1: matrix to compared with matrix2.
        matrix2: matrix to compare with matrix1.

    Raises:
        ValueError: if some values at the same index are different between
        given matrices.
    """
    if not all(compare_list_values(matrix1, matrix2)):
        for i1, i2 in zip(matrix1, matrix2):
            LOGGER.debug(f'{i1} {i2}')
        raise ValueError(f'Some values do not match between {matrix1} and '
                         f'{matrix2}.')


def check_item_matrix(item: str, ref_matrix: List[float]) -> True:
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


def get_left_handed_matrix_from_transform(transform: Transform):
    matrix = get_world_matrix(f'{transform}')
    return get_left_handed_matrix(matrix)


def get_closest_axis(item: str,
                     ignore_axis=Vector3(0, 0, 0),
                     target_world_axis=Vector3(0, 0, 1)):
    """
    return the axis that is:
    - the most aligned with given world_up_axis
    - AND different from ignore_axis.
    """
    LOGGER.info(f'item: {item}')
    LOGGER.info(f'ignore_axis: {ignore_axis}')
    LOGGER.info(f'target_world_axis: {target_world_axis}')

    matrix = cmds.xform(item, q=True, m=True, ws=True)
    facing_ratios = get_facing_ratios(matrix, target_world_axis)

    up_axis_ratios = []
    for axis, ratio in zip(ignore_axis, facing_ratios):
        if axis:
            up_axis_ratios.append(0)
        else:
            up_axis_ratios.append(ratio)

    abs_ratios = [abs(_) for _ in up_axis_ratios]

    most_facing_value = max(abs_ratios)

    up_axis = []
    for ratio in up_axis_ratios:
        if abs(ratio) == most_facing_value:
            up_axis.append(ratio / abs(ratio))
        else:
            up_axis.append(0)
    return Vector3(*up_axis)
