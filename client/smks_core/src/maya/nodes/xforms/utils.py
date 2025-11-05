# Maya
from maya import cmds

# Pymel
from pymel.core.nodetypes import Transform

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import (Vector3, compare_list_values,
                                            similar_float_lists, MIRROR_VECTOR)

# Core - Maya - Bounding Boxes
from smks_core.src.maya.bounding_boxes import (get_items_bounding_box,
                                               get_dimensions_from_b_box,
                                               get_max_bounding_size)

# Core - Maya - Decorators
from smks_core.src.maya.decorators import undoable

# Core - Maya - Nodes
from smks_core.src.maya.nodes.attributes import (XFORM_ATTRIBUTES,
                                                 is_connectable_attribute)
from smks_core.src.maya.nodes.xforms.rotate_orders import (
    RO_ATTR)
from smks_core.src.maya.nodes.xforms.rotate_orders import (
    set_rotate_orders_display)

from smks_core.src.maya.nodes.dag.hierarchy import get_transforms_recursive
from smks_core.src.maya.nodes.xforms.api.matrices import get_left_handed_matrix
from smks_core.src.maya.nodes.xforms.api.vectors import get_facing_ratios
from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  set_world_matrix)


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


def get_height_and_size_from_items(transforms) -> tuple[float, float]:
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


def _set_item_rotate_order(item_name: str, ro_value: int, namespace: str):
    pre_wmtx = get_world_matrix(item_name)  # Store pre world matrix

    ro_attribute = f'{namespace}{item_name}.{RO_ATTR}'

    set_rotate_orders_display([item_name, ])

    try:
        # pre_wmtx = cmds.xform(item_name, q=True, ws=True, matrix=True)

        # ro_attribute.set(ro_value)
        cmds.setAttr(ro_attribute, ro_value)
    except Exception as e:
        LOGGER.error(e)
        # raise

    # post_wmtx = cmds.xform(item_name, q=True, ws=True, matrix=True)
    post_wmtx = get_world_matrix(item_name)  # get post world matrix for check

    i = 0

    # Store a boolean True if post value is different from pre matrix
    # value and False otherwise
    matrix_mismatch = []

    # Store a boolean True for each connectable xform attribute
    connectable_xforms = []

    for pre, post in zip(pre_wmtx, post_wmtx):

        for attr in XFORM_ATTRIBUTES:
            xform_attr = f'{item_name}.{attr}'
            connectable_xforms.append(is_connectable_attribute(xform_attr))

        if pre != post:
            matrix_mismatch.append(pre != post)
        i += 1

    # If any value mismatch between pre and post matrix occurred
    if any(matrix_mismatch):

        # If all xform attributes are connectable
        if all(connectable_xforms):
            # cmds.xform(item_name, ws=True, matrix=pre_wmtx)
            set_world_matrix(item_name, pre_wmtx)

        else:
            raise ValueError(f'Values are different and xforms are '
                             f'not connectable!')


@undoable
def set_rotate_orders(rotate_order_table: dict[str, int], namespace: str =''):
    """

    Args:
        rotate_order_table: dict of rotate order values to assign to each
        given key controller
        namespace:

    Returns:

    """
    if namespace and ':' not in namespace:
        raise NameError(f"Expected a namespace including ':', "
                        f"got '{namespace}'.")

    missing_items = []
    for item_name, ro_value in rotate_order_table.items():
        try:
            _set_item_rotate_order(item_name, ro_value, namespace)
        except Exception as e:
            missing_items.append([item_name, str(e)])
            # raise e

    if missing_items:
        LOGGER.info(
            f'{len(missing_items)}/{len(list(rotate_order_table.keys()))} '
            f'items were missing:')
        for item, message in missing_items:
            LOGGER.info(f'{SPACE}- {item} ({message})')
