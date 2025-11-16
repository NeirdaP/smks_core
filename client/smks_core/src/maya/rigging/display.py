"""Rigging Display Module."""
# Standard Libraries
from collections import OrderedDict

# Pymel
import pymel.core as pm

# Local Relative Imports
from .constants import ANIM_TYPES, SIDE_NAMES, MAYA_RGB_COLORS


def get_items_rgb_color_dict(items):
    """
    Return a dict of colors from given items, assuming their name contains
    two parts:
        - first part is an anim_type ('fk', 'ik', 'blend', 'micro', etc...)
        - second part is a side ('center', 'left', 'right')

    Args:
        items (list): list of items to query overrideColorRGB from

    Returns:

    """
    ordered_color_dict = OrderedDict()
    for anim_type in ANIM_TYPES:
        ordered_color_dict[anim_type] = OrderedDict()
        for side in SIDE_NAMES:
            ordered_color_dict[anim_type][side] = None

    for item in items:
        anim_type, side = item.name().split('_')
        item_color = pm.getAttr(f'{item}.overrideColorRGB')
        rounded_color = tuple([round(_, 2) for _ in item_color])
        ordered_color_dict[anim_type][side] = rounded_color
    return ordered_color_dict


def get_rgb_color(side, anim_type):
    """
    Return the associated color with given side and anim_type from the
    MAYA_RGB_COLORS dict.
    Args:
        side (str): full side name ('left', 'center', 'right')
        anim_type (str): anim controller type ('fk', 'ik', 'blend', 'micro',
                         'switch')

    Returns tuple(float, float, float): 0.00 to 1.00 rgb value.

    """
    return MAYA_RGB_COLORS[anim_type][side]
