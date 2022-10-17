from smks_core.logging import LOGGER, SPACE, Indent
import pymel.core as pm
from maya import cmds as mc
from smks_core.utils.python import json_tools
from smks_core.utils.maya import decorators
from smks_core.utils.maya.attributes import connections
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya import XFORM_ATTRIBUTES


RO_ATTR = 'rotateOrder'


def get_rotate_orders_table():

    ro_attributes = pm.ls('*.{}'.format(RO_ATTR))
    LOGGER.info('ro_attributes ({}):'.format(len(ro_attributes)))

    rotate_orders = {}
    for ro_attribute in ro_attributes:
        ro_attribute_type = ro_attribute.type()
        LOGGER.info('{}- {} (type: {})'.format(
            SPACE, ro_attribute, ro_attribute_type))

        rotate_order = mc.getAttr(ro_attribute.name())
        LOGGER.info('{}- rotate_order: {}'.format(SPACE * 2, rotate_order))
        node_name = ro_attribute.nodeName()
        if rotate_order:
            # controller_key = str(ro_attribute.nodeName(stripNamespace=True))
            try:
                key = str(node_name.name(stripNamespace=True))
            except AttributeError:
                LOGGER.warning(
                    'node \'{}\' is of type {}. Using it as key.'.format(
                        node_name, ro_attribute_type))
                key = str(node_name)
            LOGGER.info('{}key: {}'.format(SPACE * 3, key))
            rotate_orders[key] = rotate_order

    rotate_orders = json_tools.clean_dict(rotate_orders)
    return rotate_orders


def set_item_rotate_order(item_name, ro_value, namespace, indent=0):
    ind = Indent(indent)

    item = pymel_tools.get_pymel_item(item_name)
    LOGGER.debug('{}- {} ({})'.format(ind.nt(1), item, type(item)))

    LOGGER.debug('{}Getting ro_attribute from item \'{}\'...'.format(
        ind.nt(2), item))
    ro_attribute = pm.Attribute(
        '{}{}.{}'.format(namespace, item.name(), RO_ATTR))

    set_rotate_orders_display([item, ])

    LOGGER.debug('{}ro_attribute: {}'.format(ind.nt(2), ro_attribute))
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
            LOGGER.debug('{}attr: {}'.format(ind.nt(1), attr))
            xform_attr = pm.Attribute('{}.{}'.format(item.name(), attr))
            LOGGER.debug('{}xform_attr: {}'.format(ind.nt(2), xform_attr))
            connectable_xforms.append(
                connections.check_connectable_attribute(xform_attr))

        LOGGER.debug('{}connectable_xforms: {}'.format(
            ind.nt(2), connectable_xforms))

        if pre != post:
            LOGGER.debug('{}- {}'.format(ind.nt(1), item))
            LOGGER.debug('{}i: {}'.format(ind.nt(2), i))
            LOGGER.debug('{}pre: {}'.format(ind.nt(3), pre))
            LOGGER.debug('{}post: {}'.format(ind.nt(3), post))
            LOGGER.debug(
                '{}Values are different!'.format(ind.nt(4)))
            matrix_mismatch.append(pre != post)
        i += 1

    # If any value mismatch between pre and post matrix occured
    if any(matrix_mismatch):
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))
        LOGGER.debug('{}i: {}'.format(ind.nt(2), i))
        LOGGER.debug('{}pre: {}'.format(ind.nt(3), pre))
        LOGGER.debug('{}post: {}'.format(ind.nt(3), post))

        # If all xform attribures are connectable
        if all(connectable_xforms):
            LOGGER.debug('{}Xforms are connectable.'.format(ind.nt(3)))
            LOGGER.debug('{}Re-Applying pre world matrix...'.format(
                ind.nt(4)))
            pm.xform(item, ws=True, matrix=pre_wmtx)
        else:
            raise ValueError(
                '{}Values are different and xforms are not connectable!'
                .format(ind.nt(4)))


@decorators.undoable
def set_rotate_orders(rotate_order_table, namespace='', indent=0):
    """
    :param rotate_order_table: dict of rotate order values to assign to each
    given key controller
    """
    ind = Indent(indent)

    if namespace and ':' not in namespace:
        raise NameError(
            'Expected a namespace including \':\', got \'{}\''.format(
                namespace))

    LOGGER.debug('{}Setting rotate_orders...'.format(ind.nt()))
    missing_items = []
    for item_name, ro_value in rotate_order_table.items():
        try:
            set_item_rotate_order(item_name, ro_value, namespace)
        except Exception as e:
            missing_items.append([item_name, str(e)])
            # raise e

    if missing_items:
        LOGGER.info('{}/{} items were missing:'.format(
            len(missing_items), len(list(rotate_order_table.keys()))))
        for item, message in missing_items:
            LOGGER.info('{}- {} ({})'.format(SPACE, item, message))


def set_rotate_orders_display(items):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    for item in items:
        pymel_item = pymel_tools.get_pymel_item(item)
        pymel_item.rotateOrder.set(k=False, cb=True, lock=False)
