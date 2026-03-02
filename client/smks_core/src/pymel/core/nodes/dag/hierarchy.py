from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER


def parent_items(item, controller):
    pm.parent(item, controller)
    for attr in ('r', 'jo'):
        for axis in 'xyz':
            try:
                full_attr = pm.PyNode(f'{item}.{attr}{axis}')
                full_attr.set(0)
            except pm.MayaAttributeError as e:
                LOGGER.warning(e)


def parent_shape(ref_shape, item):
    ref_shape = pm.parent(ref_shape, item, r=True, s=True)[0]
    return ref_shape


def unparent(item):
    """Unparent item and returns his previous parent's name."""
    stored_item_parent = pm.listRelatives(item, p=True)
    pm.parent(item, world=True)
    return stored_item_parent
