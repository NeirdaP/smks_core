# Maya
import traceback
from math import isclose

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.files import clean_dict
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import (similar_float_lists, AXES,
                                            compare_list_values)
from smks_core.src.smks_utils.python import check_type
from .attributes import set_attribute

# Core - Maya
from .dag.exceptions import RotateOrderMismatchError

# Local Imports
from .attributes.constants import RO_ATTR
from .attributes.enums import RotateOrder
from .dag.transforms.utils import (set_transform_rotate_order,
                                   get_transform_rotate_order,
                                   get_world_matrix,
                                   set_rotate_orders_display)
from ..maths_utils import compare_matrices


def check_rotate_order(transform_a: str, transform_b: str):
    ro_a = get_transform_rotate_order(transform_a)
    ro_b = get_transform_rotate_order(transform_b)
    if ro_a != ro_b:
        LOGGER.warning(f'{transform_a}: {ro_a}')
        LOGGER.warning(f'{transform_b}: {ro_b}')
        raise RotateOrderMismatchError(f'{transform_a} and {transform_b} '
                                       f'have mismatching rotate orders.')


def get_rotate_orders_table():
    ro_attributes = cmds.ls(f'*.{RO_ATTR}')
    LOGGER.info(f'ro_attributes ({len(ro_attributes)}):')

    rotate_orders = {}
    for ro_attribute in ro_attributes:
        ro_attribute_type = ro_attribute.type()
        LOGGER.info(f'{SPACE}- {ro_attribute} (type: {ro_attribute_type})')

        rotate_order = cmds.getAttr(ro_attribute.name())
        LOGGER.info(f'{SPACE * 2}- rotate_order: {rotate_order}')
        node_name = ro_attribute.nodeName()
        if rotate_order:
            try:
                key = str(node_name.name(stripNamespace=True))
            except AttributeError:
                LOGGER.warning(f'node \'{node_name}\' is of type '
                               f'{ro_attribute_type}. Using it as key.')
                key = str(node_name)
            LOGGER.info(f'{SPACE * 3}key: {key}')
            rotate_orders[key] = rotate_order

    rotate_orders = clean_dict(rotate_orders)
    return rotate_orders


def _set_rotate_orders(ro_table: dict[str, RotateOrder]):
    for controller_name, rotate_order in ro_table.items():
        set_transform_rotate_order(controller_name, rotate_order)
    set_rotate_orders_display(tuple(ro_table.keys()))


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
    bend_anim_matrix = get_world_matrix(item)
    if not similar_float_lists(bend_anim_matrix, ref_matrix):
        raise ValueError(f'Expected matrix:\n{ref_matrix}\nfor new '
                         f'bend_anim {item}, got:\n'
                         f'{bend_anim_matrix}')
    return True


def check_matrices_are_identical(item_a: str, item_b: str):
    """

    Args:
        item_a:
        item_b:

    Raises:
        ValueError: If item_a and item_b have different world matrices.
    """
    matrix_a = get_world_matrix(item_a)
    matrix_b = get_world_matrix(item_b)
    errors = 0
    for i, (a, b) in enumerate(zip(matrix_a, matrix_b)):
        if not isclose(a, b):
            print(f"[!] {i}: {a} != {b}")
            errors += 1
        else:
            print(f"[+] {i}: {a} == {b}")
    if errors:
        raise ValueError(f"[!] {item_a=} & {item_b=} have different world "
                     f"matrices")
    LOGGER.info(f"[+] {item_a=} & {item_b=} have similar world matrices")


def parent_dag_nodes(child: str, parent: str):
    """

    Args:
        child:
        parent:

    Returns:

    """
    check_type(child, str, 'item')
    check_type(parent, str, 'parent')

    try:
        cmds.parent(child, parent)
    except Exception as e:
        traceback.print_exc()
        LOGGER.error(f'Unable to parent {child} to {parent}: {e}')
        raise

    for attr in ('r', 'jo'):
        full_attr = f'{child}.{attr}'
        if not cmds.objExists(full_attr):
            continue
        LOGGER.info(f'Resetting {full_attr} attribute...')
        for axis in AXES:
            try:
                set_attribute(child, f"{attr}{axis}", 0)
            except Exception as e:
                traceback.print_exc()
                raise
