import operator
from typing import Union, Tuple, List

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.constants import MAYA_COLORS, MAYA_COLOR_INDICES
from smks_core.src.maya.nodes.dag.colors.utils import get_rgb_code_from_index
from smks_core.src.python.object_types import check_type


def sorted_colors():
    """
    Print sorted colors.
    TODO - Remove or Finish Implementing
    """
    my_dict = {'a': 1,
               'b': 2,
               'c': 3,
               'd': 10,
               'e': 20,
               'f': 0,
               'g': 100,
               'h': 3}

    items_list = list(my_dict.items())
    items_list.sort(reverse=True)
    LOGGER.debug(items_list)

    sorted_x = sorted(list(my_dict.items()), key=operator.itemgetter(1))
    LOGGER.debug(sorted_x)
    for color in MAYA_COLORS:
        LOGGER.debug('{}- {}'.format(SPACE, color))


def get_color_index(queried_color: str) -> int:
    """Return Maya index matching with queried color name."""
    return MAYA_COLOR_INDICES.get(queried_color)


def get_color_name_from_index(queried_index):
    """Return color name  matching with queried Maya color index."""
    return MAYA_COLORS[queried_index][0]


def get_rgb_code_from_name(queried_color):
    """Return color name matching with queried Maya color index."""
    index = get_color_index(queried_color)
    return get_rgb_code_from_index(index)


def check_color_format(color: Union[Tuple, List]):
    """
    Args:
        color:

    Raises:
        TypeError: if color is not of type tuple or list.
        ValueError: if color is not of length 3.

    """
    check_type(color, (tuple, list), 'color')
    if not len(color) == 3:
        raise ValueError(f'Expected an rgb color with 3 components, '
                         f'got: {color}.')
