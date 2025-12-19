from smks_core.src.smks_utils.colors import Color, PrefColor

# Local
from .constants import MAYA_COLORS


def get_color_index(color: Color) -> int:
    """Return index of the color in the MayaColor enum."""
    for index, enum_member in enumerate(MAYA_COLORS):
        if enum_member.value == color:
            return index
    raise ValueError(f"Color {color} not found in MayaColor enum.")
    # return MAYA_COLOR_INDICES.get(color)



def get_rgb_code_from_name(queried_color: str) -> Color:
    """Return color name matching with queried Maya color index."""
    for maya_color in list(PrefColor):
        if maya_color.name.lower() == queried_color.lower():
            return maya_color.value


