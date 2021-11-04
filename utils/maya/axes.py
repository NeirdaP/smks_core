"""Axes."""
from smks_core.utils.python import logging_tools
# import maya.cmds
import pymel.core as pm
from . import lib

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_local_axes_state(item):
    """
    :param item: Maya item (string or pm.PyNode)
    :return: Boolean state of item's local Rotation Axes display
    :rtype: bool
    """
    if not pm.objExists(item):
        raise RuntimeError('item {} does not exist.'.format(item))
    LOGGER.info('Checking current local axis state of item {}'.format(item))
    LOGGER.info('pm.toggle(\'{}\', la=True, q=True)'.format(item))
    state = pm.toggle(item, la=True, q=True)
    LOGGER.debug('state: {}'.format(state))
    return state


def hide_local_axes(item):
    LOGGER.info('Hiding local axes of item {}'.format(item))
    state = get_local_axes_state(item)
    if state:
        pm.toggle(item, la=True)


def show_local_axes(item):
    state = get_local_axes_state(item)
    if not state:
        pm.toggle(item, la=True)


def hide_items_local_axes(items):
    """Hide tems Local Axes."""
    LOGGER.info('{} items'.format(len(items)))
    for item in items:
        LOGGER.info('{}- {}'.format(SPACE, item))
        hide_local_axes(item)


def show_items_local_axes(items):
    for item in items:
        show_local_axes(item)


def get_axis_from_vector(vector_axis):
    # try:
    #     return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    # except Exception:
    #     raise ValueError(
    #         '{} is not a valid vector axis value'.format(vector_axis))
    matching_indexes = []
    for i, ref_axis in enumerate(lib.ALL_AXES_VEC):
        matching = True
        for test_value, ref_value in zip(vector_axis, ref_axis):
            if not test_value == ref_value:
                matching = False
        if matching:
            LOGGER.debug('Found matching axis: {}'.format(ref_axis))
            matching_indexes.append(i)

    if len(matching_indexes) > 1:
        raise ValueError(
            'More than one ({}) reference axis matches input axis {}'.format(
                len(matching_indexes), vector_axis))
    return lib.ALL_AXES[matching_indexes[0]]


def get_axis_from_name(axis_name):
    try:
        return lib.ALL_AXES_VEC[lib.ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError('{} is not a valid axis name'.format(axis_name))
