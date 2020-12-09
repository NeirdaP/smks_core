"""Axes."""
import logging
# import maya.cmds
import pymel.core as pm
from . import lib

SPACE = ' ' * 4


def get_local_axes_state(item):
    logging.debug('Checking current local axis state of item {}'.format(item))
    state = pm.toggle(item, la=True, q=True)
    logging.debug('state: {}'.format(state))
    return state


def hide_local_axes(item):
    state = get_local_axes_state(item)
    if state:
        pm.toggle(item, la=True)


def show_local_axes(item):
    state = get_local_axes_state(item)
    if not state:
        pm.toggle(item, la=True)


def hide_items_local_axes(items):
    """Hide tems Local Axes."""
    logging.debug('{} items'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))
        hide_local_axes(item)


def show_items_local_axes(items):
    for item in items:
        show_local_axes(item)


def get_axis_from_vector(vector_axis):
    try:
        return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    except Exception:
        raise ValueError(
            '{} is not a valid vector axis value'.format(vector_axis))


def get_axis_from_name(axis_name):
    try:
        return lib.ALL_AXES_VEC[lib.ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError('{} is not a valid axis name'.format(axis_name))
