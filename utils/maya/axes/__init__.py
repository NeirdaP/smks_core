"""Axes."""
from smks_core.logging import LOGGER, SPACE
# import maya.cmds
import pymel.core as pm
# from . import lib

AXES = tuple('xyz')
NEG_AXES = ['-' + a for a in AXES]
ALL_AXES = tuple(list(AXES) + list(NEG_AXES))
AXES_VEC = []
NEG_AXES_VEC = []
for i, a in enumerate(AXES):
    str_repr = '{0:03b}'.format(4 >> i)
    axis = tuple([int(x) for x in list(str_repr)])
    neg_axis = tuple([x * -1 for x in axis])
    AXES_VEC.append(axis)
    NEG_AXES_VEC.append(neg_axis)
ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC
MIRROR_PLANES = tuple(['xy', 'xz', 'yz'])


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


def get_axis_from_vector(vector_axis):
    """
    Return an axis name from 3D axis vector
    :param vector_axis: £d vector axis
    :type vector_axis: tuple, list
    :return: axis name
    :rtype: str
    """
    # try:
    #     return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    # except Exception:
    #     raise ValueError(
    #         '{} is not a valid vector axis value'.format(vector_axis))
    matching_indexes = []
    for i, ref_axis in enumerate(ALL_AXES_VEC):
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
    return ALL_AXES[matching_indexes[0]]


def get_axis_from_name(axis_name):
    try:
        return ALL_AXES_VEC[ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError('{} is not a valid axis name'.format(axis_name))
