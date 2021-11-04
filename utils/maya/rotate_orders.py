from smks_core.utils.python import logging_tools
import pymel.core as pm
from maya import cmds as mc
from smks_core.utils.python import json_tools


SPACE = ' ' * 4

RO_ATTR = 'rotateOrder'
LOGGER = logging_tools.get_smks_core_logger()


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


def set_rotate_orders(rotate_order_table, namespace=''):
    """
    :param rotate_order_table: dict of rotate order values to assign to each
    given key controller
    """
    if namespace and ':' not in namespace:
        raise NameError(
            'Expected a namespace including \':\', got \'{}\''.format(
                namespace))

    missing_items = []
    LOGGER.info('Setting rotate_orders...')
    for item, ro_value in rotate_order_table.iteritems():
        LOGGER.info('{}- {}'.format(SPACE, item))
        try:
            LOGGER.debug('{}Getting ro_attribute from item \'{}\'...'.format(
                SPACE * 2, item))
            ro_attribute = pm.Attribute(
                '{}{}.{}'.format(namespace, item, RO_ATTR))
        except pm.MayaAttributeError as e:
            LOGGER.warning(e.message)
            missing_items.append(item)
        LOGGER.info('{}ro_attribute: {}'.format(SPACE * 2, ro_attribute))
        try:
            pm.setAttr(ro_attribute, ro_value)
        except Exception as e:
            LOGGER.error(e.message)
            raise

    if missing_items:
        LOGGER.info('{}/{} items were missing:'.format(
            len(missing_items), len(rotate_order_table.keys())))
        for item in missing_items:
            LOGGER.info('{}- {}'.format(SPACE, item))


def set_rotate_orders_display(items):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    for item in items:
        item.rotateOrder.set(k=False, cb=True, lock=False)
