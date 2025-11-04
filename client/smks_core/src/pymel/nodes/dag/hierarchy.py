from pymel import core as pm
from pymel.core.nodetypes import Transform, Joint
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type


def parent_items(item, controller):
    check_type(item, [str, Transform, Joint], 'item')
    check_type(controller, [str, Transform, Joint], 'controller')

    pm.parent(item, controller)
    for attr in ('r', 'jo'):
        for axis in 'xyz':
            try:
                full_attr = pm.PyNode(f'{item}.{attr}{axis}')
                full_attr.set(0)
            except pm.MayaAttributeError as e:
                LOGGER.warning(e)
