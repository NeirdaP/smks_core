"""Axes."""
from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER, SPACE


def get_local_axes_state(item: str):
    """
    :param item: Maya item string
    :return: Boolean state of item's local Rotation Axes display
    :rtype: bool
    """
    if not cmds.objExists(item):
        raise RuntimeError('item {} does not exist.'.format(item))
    LOGGER.debug('Checking current local axis state of item {}'.format(item))
    LOGGER.debug('cmds.toggle(\'{}\', la=True, q=True)'.format(item))
    state = cmds.toggle(item, la=True, q=True)
    LOGGER.debug('state: {}'.format(state))
    return state


def hide_local_axes(item: str):
    LOGGER.debug('Hiding local axes of item {}'.format(item))
    state = get_local_axes_state(item)
    if state:
        cmds.toggle(item, la=True)


def hide_items_local_axes(items: list[str]):
    """Hide tems Local Axes."""
    LOGGER.debug('{} items'.format(len(items)))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
        hide_local_axes(item)


def show_local_axes(item: str):
    state = get_local_axes_state(item)
    if not state:
        cmds.toggle(item, la=True)


def show_items_local_axes(items: list[str]):
    for item in items:
        show_local_axes(item)
