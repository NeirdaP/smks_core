# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import (Vector3, compare_list_values,
                                            similar_float_lists, MIRROR_VECTOR)

# Local Relative Imports
from .api.vectors import get_facing_ratios
from .constants import MAYA_IDENTITY


def copy_anim_xforms(original_anim: str, mirror_anim: str = None):
    original_matrix = cmds.xform(original_anim, q=True, ws=False, matrix=True)
    cmds.xform(mirror_anim, ws=False, matrix=original_matrix)


def mirror_center_anim(
        anim: str,
        mirror_t_vector: tuple[int] | list[int] = (-1, 1, 1),
        mirror_r_vector: tuple[int] | list[int] = (1, -1, -1)):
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


def switch_anims_xforms(original_anims: list[str], mirror_anims: list[str]):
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
