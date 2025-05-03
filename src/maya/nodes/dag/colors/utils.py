from typing import Union

from pymel.core.nodetypes import Joint, Transform

from smks_core.src.colors.data_formats import IntegerColor
from smks_core.src.maya.constants import MAYA_COLORS


def extract_item_color(item: Union[Transform, Joint]):
    """
    Get the color name based on the shape's overrideColor of given item.
    Args:
        item: Maya transform

    Returns:
         color rgb code
    """
    color_index = item.getShape().overrideColor.get()
    return IntegerColor(*get_rgb_code_from_index(color_index))


def get_rgb_code_from_index(queried_index: int):
    """Return base 1 RGB code. matching with queried maya color index."""
    int_color: IntegerColor = MAYA_COLORS[queried_index].value
    return int_color.as_float()
