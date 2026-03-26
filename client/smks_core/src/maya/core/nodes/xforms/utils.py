# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import (Vector3, compare_list_values,
                                            similar_float_lists, MIRROR_VECTOR,
                                            get_mirror_local_position)
from smks_core.src.smks_utils.python import check_type

# Local Relative Imports
from .api.vectors import get_facing_ratios
from smks_core.src.maya.core.nodes.dag.constants import MAYA_IDENTITY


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

    matrix = get_world_matrix(item)
    facing_ratios = get_facing_ratios(matrix, target_world_axis)

    # Map the indices of facing_ratios to their respective local canonical axes
    local_axes = [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)]
    best_axis = Vector3(0, 0, 0)
    max_dot = -1

    for i, local_axis in enumerate(local_axes):
        # 1. Safe local-to-local check. Skip the axis we want to ignore.
        if abs(local_axis @ ignore_axis) > 0.9:
            continue

        # 2. Grab the scalar dot product for this specific axis
        ratio = facing_ratios[i]
        abs_ratio = abs(ratio)

        # 3. Find the most aligned axis
        if abs_ratio > max_dot:
            max_dot = abs_ratio

            # This comparison now works perfectly because ratio is a float
            direction = 1.0 if ratio >= 0 else -1.0
            best_axis = local_axis * direction

    # up_axis_ratios = []
    # for axis, ratio in zip(ignore_axis, facing_ratios):
    #     if axis:
    #         up_axis_ratios.append(0)
    #     else:
    #         up_axis_ratios.append(ratio)

    # abs_ratios = [abs(_) for _ in up_axis_ratios]
    #
    # most_facing_value = max(abs_ratios)
    #
    # up_axis = []
    # for ratio in up_axis_ratios:
    #     if abs(ratio) == most_facing_value:
    #         up_axis.append(ratio / abs(ratio))
    #     else:
    #         up_axis.append(0)
    # return Vector3(*up_axis)
    return best_axis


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
