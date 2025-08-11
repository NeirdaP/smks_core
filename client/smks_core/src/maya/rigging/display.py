"""Rigging Display Module."""
import pymel.core as pm

from collections import OrderedDict

from smks_core.src.colors.enums import PrefColor
# from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions.supamonks.constants import SIDES

from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
# from smks_core.src.maya import MayaColor

from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.rigging.naming import get_item_side


# from smks_core.src.maya import get_item_side
# from smks_core.src.maya import SIDES


class AnimTypes:
    FK = 'fk'
    IK = 'ik'
    BLEND = 'blend'
    BEND = 'bend'
    MICRO = 'micro'
    SWITCH = 'switch'
    SPECIAL = 'special'


class Side:
    LEFT = 'left'
    RIGHT = 'right'
    CENTER = 'center'


ANIM_TYPES = (AnimTypes.FK, AnimTypes.IK, AnimTypes.BLEND, AnimTypes.MICRO,
              AnimTypes.SWITCH, AnimTypes.SPECIAL)
SIDE_NAMES = (Side.LEFT, Side.CENTER, Side.RIGHT)

MAYA_RGB_COLORS = OrderedDict(
    [(AnimTypes.FK, OrderedDict([
        (Side.LEFT, PrefColor.BLUE.value),  # (-0.89, -0.41, 4.14)
        (Side.CENTER, PrefColor.YELLOW.value),  #(1.0, 1.0, 0.0))
        (Side.RIGHT, PrefColor.RED.value)  # (1.3, 0.04, 0.01)
    ])),
     (AnimTypes.IK, OrderedDict([
         (Side.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (Side.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (Side.RIGHT, PrefColor.PINK.value)])),  # (1.76, 0.36, 0.33)
     (AnimTypes.BLEND, OrderedDict([
         (Side.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (Side.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (Side.RIGHT, PrefColor.PINK.value)  # (1.76, 0.36, 0.33)
     ])),
     (AnimTypes.BEND, OrderedDict([
         (Side.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (Side.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (Side.RIGHT, PrefColor.PINK.value)  # (1.76, 0.36, 0.33)
     ])),
     (AnimTypes.MICRO, OrderedDict([
         (Side.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.19, 0.31, 0.49)
         (Side.CENTER, PrefColor.LIGHT_YELLOW.value),  # (0.37, 0.32, 0.05)
         (Side.RIGHT, PrefColor.PINK.value)])  # (0.74, 0.17, 0.13))
      ),
     (AnimTypes.SWITCH, OrderedDict([
         (Side.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.49, 7.7, 4.43)
         (Side.CENTER, PrefColor.LIGHT_YELLOW.value),  # (6.56, 8.31, 0.01)
         (Side.RIGHT, PrefColor.PINK.value)  # (2.77, 0.6, 0.57)
     ])),
     (AnimTypes.SPECIAL, OrderedDict([
         (Side.LEFT, PrefColor.COOL_BLUE.value),  # (0.31, 0.21, 6.05)
         (Side.CENTER, PrefColor.GREEN.value),  # (0.0, 1.0, 0.0)
         (Side.RIGHT, PrefColor.REDDISH_ORANGE.value)  # (1.66, 0.27, 0.15)
     ]))])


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


@undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise ValueError(f'Expected a list of items to set color on, '
                         f'got {items}.')

    LOGGER.debug(f'Setting au color on {len(items)} items:')
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')

        LOGGER.debug(f"{SPACE * 2}Getting item's side...")
        side = get_item_side(item)
        if side not in SIDES:
            LOGGER.debug(f'{SPACE * 3}Unrecognized side {side}')
            LOGGER.warning(f'Unrecognized side {side}')
        for part in COLOR_SPECIALS:
            if part in str(item):
                LOGGER.debug(f'{SPACE}- {item}')
                side = SideName.SPECIAL_CENTER
        LOGGER.debug(f'{SPACE * 3}side: {side}')

        LOGGER.debug(f"{SPACE * 2}Getting corresponding color...")
        color = COLORS.get(side, DEFAULT_COLOR)
        LOGGER.debug(f"{SPACE * 3}Setting color: '{color}'")
        set_color(str(item), color)


DEFAULT_COLOR = MayaColor.YELLOW.value
COLORS = {'l'                     : MayaColor.BLUE.value,
          'r'                     : MayaColor.RED.value,
          'c'                     : DEFAULT_COLOR,
          'f'                     : DEFAULT_COLOR,
          'b'                     : DEFAULT_COLOR,
          SideName.LEFT           : MayaColor.BLUE.value,
          SideName.RIGHT          : MayaColor.RED.value,
          SideName.CENTER         : DEFAULT_COLOR,
          SideName.EXPLICIT_CENTER: DEFAULT_COLOR,
          SideName.SPECIAL_CENTER : MayaColor.GREEN.value}
COLOR_SPECIALS = ('_root_', '_head_', '_prop_')
