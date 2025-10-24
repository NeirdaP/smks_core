"""Axes."""
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
import pymel.core as pm


def get_local_axes_state(item):
    """
    :param item: Maya item (string or pm.PyNode)
    :return: Boolean state of item's local Rotation Axes display
    :rtype: bool
    """
    if not pm.objExists(item):
        raise RuntimeError('item {} does not exist.'.format(item))
    LOGGER.debug('Checking current local axis state of item {}'.format(item))
    LOGGER.debug('pm.toggle(\'{}\', la=True, q=True)'.format(item))
    state = pm.toggle(item, la=True, q=True)
    LOGGER.debug('state: {}'.format(state))
    return state


def hide_local_axes(item):
    LOGGER.debug('Hiding local axes of item {}'.format(item))
    state = get_local_axes_state(item)
    if state:
        pm.toggle(item, la=True)


def hide_items_local_axes(items):
    """Hide tems Local Axes."""
    LOGGER.debug('{} items'.format(len(items)))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
        hide_local_axes(item)


def show_local_axes(item):
    state = get_local_axes_state(item)
    if not state:
        pm.toggle(item, la=True)


def show_items_local_axes(items):
    for item in items:
        show_local_axes(item)
