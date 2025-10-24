from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent
import pymel.core as pm
from maya import cmds as mc

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.exceptions import RotateOrderMismatchError
from smks_core.src.maya.nodes.attributes.checks import is_connectable_attribute
from smks_core.src.maya.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.smks_utils.files import clean_dict


RO_ATTR = 'rotateOrder'


def _set_rotate_orders_display(items):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    for item in items:
        pymel_item = get_pymel_item(item)
        pymel_item.rotateOrder.set(k=False, cb=True, lock=False)


def _set_item_rotate_order(item_name, ro_value, namespace, indent=0):
    ind = Indent(indent)

    item = get_pymel_item(item_name)

    ro_attribute = pm.PyNode(f'{namespace}{item.name()}.{RO_ATTR}')

    _set_rotate_orders_display([item, ])

    try:
        pre_wmtx = pm.xform(item, q=True, ws=True, matrix=True)
        # pm.setAttr(ro_attribute, ro_value)
        ro_attribute.set(ro_value)
    except Exception as e:
        LOGGER.error(e)
        # raise

    post_wmtx = pm.xform(item, q=True, ws=True, matrix=True)

    i = 0

    # Store a boolean True if post value is different from pre matrix
    # value and False otherwise
    matrix_mismatch = []

    # Store a boolean True for each connectable xform attribute
    connectable_xforms = []

    for pre, post in zip(pre_wmtx, post_wmtx):

        for attr in XFORM_ATTRIBUTES:
            xform_attr = pm.PyNode(f'{item.name()}.{attr}')
            connectable_xforms.append(is_connectable_attribute(xform_attr))

        if pre != post:
            matrix_mismatch.append(pre != post)
        i += 1

    # If any value mismatch between pre and post matrix occurred
    if any(matrix_mismatch):

        # If all xform attributes are connectable
        if all(connectable_xforms):
            pm.xform(item, ws=True, matrix=pre_wmtx)
        else:
            raise ValueError(f'{ind.nt(4)}Values are different and xforms are '
                             f'not connectable!')


@undoable
def set_rotate_orders(rotate_order_table: dict, namespace: str =''):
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


def get_rotate_orders_table():

    ro_attributes = pm.ls(f'*.{RO_ATTR}')
    LOGGER.info(f'ro_attributes ({len(ro_attributes)}):')

    rotate_orders = {}
    for ro_attribute in ro_attributes:
        ro_attribute_type = ro_attribute.type()
        LOGGER.info(f'{SPACE}- {ro_attribute} (type: {ro_attribute_type})')

        rotate_order = mc.getAttr(ro_attribute.name())
        LOGGER.info(f'{SPACE * 2}- rotate_order: {rotate_order}')
        node_name = ro_attribute.nodeName()
        if rotate_order:
            # controller_key = str(ro_attribute.nodeName(stripNamespace=True))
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


def check_rotate_order(transform_a: str, transform_b: str):
    ro_a = get_transform_rotate_order(transform_a)
    ro_b = get_transform_rotate_order(transform_b)
    if ro_a != ro_b:
        LOGGER.warning(f'{transform_a}: {ro_a}')
        LOGGER.warning(f'{transform_b}: {ro_b}')
        raise RotateOrderMismatchError(f'{transform_a} and {transform_b} '
                                       f'have mismatching rotate orders.')
