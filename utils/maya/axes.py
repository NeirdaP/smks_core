"""Axes."""
import logging
import maya.cmds
from . import lib

SPACE = ' ' * 4


def get_local_axes_state(item):
    logging.debug('Checking current local axis state of item {}'.format(item))
    state = maya.cmds.toggle(item, la=True, q=True)
    logging.debug('state: {}'.format(state))
    return state


def hide_local_axes(item):
    state = get_local_axes_state(item)
    if state:
        maya.cmds.toggle(item, la=True)


def show_local_axes(item):
    state = get_local_axes_state(item)
    if not state:
        maya.cmds.toggle(item, la=True)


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


def get_closest_axis(item, ignore_axis=(0, 0, 0), target_world_axis=(0, 0, 1)):
    """
    return the axis that is the more aligned with given world_up_axis, that is
     not ignore_axis.
    """

    facing_ratios = xforms.get_facing_ratios(item, target_world_axis)
    logging.info('facing_ratios: {}'.format(facing_ratios))

    up_axis_ratios = []
    for axis, ratio in zip(ignore_axis, facing_ratios):
        if axis:
            up_axis_ratios.append(0)
        else:
            up_axis_ratios.append(ratio)
    logging.info('up_axis_ratios: {}'.format(up_axis_ratios))

    abs_ratios = [abs(_) for _ in up_axis_ratios]
    logging.info('abs_ratios: {}'.format(abs_ratios))

    most_facing_value = max(abs_ratios)
    logging.info('most_facing_value: {}'.format(most_facing_value))

    up_axis = []
    for ratio in up_axis_ratios:
        if abs(ratio) == most_facing_value:
            up_axis.append(ratio / abs(ratio))
        else:
            up_axis.append(0)
    logging.info('up_axis: {}'.format(up_axis))
    return up_axis
