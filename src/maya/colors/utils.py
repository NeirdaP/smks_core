from typing import Union, Tuple, List

from smks_core.src.colors.data_formats import IntegerColor, FloatColor
from smks_core.src.maya.constants import MAYA_COLORS
from smks_core.src.maya.enums import MayaColor
from smks_core.src.maya.nodes.dag.colors.utils import get_rgb_code_from_index
from smks_core.src.python.object_types import check_type


def get_color_index(color: IntegerColor) -> int:
    """Return index of the color in the MayaColor enum."""
    for index, enum_member in enumerate(MAYA_COLORS):
        if enum_member.value == color:
            return index
    raise ValueError(f"Color {color} not found in MayaColor enum.")
    # return MAYA_COLOR_INDICES.get(color)



def get_rgb_code_from_name(queried_color: str) -> IntegerColor:
    """Return color name matching with queried Maya color index."""
    for maya_color in list(MayaColor):
        if maya_color.name.lower() == queried_color.lower():
            return maya_color.value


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


def normalize_color(color: Union[IntegerColor, FloatColor]):
    """Normalize color for Maya (FloatColor)"""
    if isinstance(color, IntegerColor):
        color = color.as_float()
    check_type(color, FloatColor)
    return color
