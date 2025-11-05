# Maya
from maya import cmds

from smks_core.src.smks_utils.files import clean_dict
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.python import check_type

from smks_core.src.maya.exceptions import RotateOrderMismatchError
from smks_core.src.maya.nodes.xforms.enums import MayaXform

# Local Relative Imports
from .enums import RotateOrder
from .constants import RO_ATTR


# region Public Functions
def get_transform_rotate_order(transform: str) -> RotateOrder:
    rotate_order_str = cmds.getAttr(f'{transform}.{RO_ATTR}',
                                    asString=True)
    return RotateOrder(rotate_order_str)


def set_transform_rotate_order(transform: str, rotate_order: RotateOrder):
    check_type(transform, str, 'transform')
    assert cmds.objExists(transform)
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)
    check_type(rotate_order, RotateOrder, 'rotate_order')
    cmds.setAttr(f'{transform}.ro', rotate_order.value)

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


def set_rotate_orders_display(items: list[str] | tuple[str]):
    """
    Set items rotate order settable and visible in the channel box but
    non-keyable.
    """
    for item in items:
        # pymel_item = get_pymel_item(item)
        # pymel_item.rotateOrder.set(k=False, cb=True, lock=False)
        cmds.setAttr(f'{item}.{RO_ATTR}', k=False, cb=True, lock=False)
# endregion