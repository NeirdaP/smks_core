from pymel.core.nodetypes import Transform

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.shaders import assign_lambert
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.enums import (
    GuideType, GuideColor)
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.shaders\
    import get_guide_shader_from_side, get_guide_shader_from_type


# region Public Functions
def set_guide_color(limb: MayaLimb, guide: Transform, side=None):
    """
    Assign both a wireframe (shape) color and a shader to the given guide.
    On three sides limbs a side should be provided.
    Args:
        limb:
        guide:
        side: this argument is mandatory on three sides limbs such as the
        Mouth.

    Returns:

    """
    limb_sides = limb.limb_sides
    if limb_sides == 1:
        # use type to color guides on single sided limbs
        _set_guide_color_from_type(limb, guide)
    elif limb_sides == 3:
        # use side to color guides on three sided limbs
        _set_color_from_side(guide, side=side)
    else:
        raise NotImplementedError(f'Expected a limb with either 1 or 3 '
                                  f'sides, got: {limb_sides}.')
# endregion


# region Private Functions
def _get_guide_color_from_side(guide_side: SideName) -> Color:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_side: guide side name

    Returns:
        Color name.
    """
    # guide_colors = {SideName.CENTER: GuideColor.BASE,
    #                 SideName.LEFT: GuideColor.LEFT,
    #                 SideName.RIGHT : GuideColor.RIGHT}
    # return guide_colors.get(guide_side)
    return GuideColor[guide_side.upper()].value


def _set_color_from_side(guide: Transform, side: SideName):
    guide_name = f'{guide}'
    color = _get_guide_color_from_side(side)
    set_color(guide_name, color)
    shader = get_guide_shader_from_side(side)
    assign_lambert([guide_name, ], shader, use_existing=True)


def _get_guide_color_from_type(guide_type: GuideType) -> Color:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_type: guide type name (base, split, up or tip)

    Returns:
        Color name.
    """
    return GuideColor[guide_type.value.upper()].value


def _set_guide_color_from_type(limb, guide: Transform):
    guide_type = _get_guide_type(limb, guide)
    color = _get_guide_color_from_type(guide_type)
    shader = get_guide_shader_from_type(guide_type)
    guide_name = f'{guide}'
    set_color(guide_name, color)
    assign_lambert([guide_name, ], shader, use_existing=True)


def _get_guide_type(limb: MayaLimb, guide: Transform) -> GuideType:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        limb:
        guide: guide transform

    Returns:
        Color name.
    """
    if not guide:
        raise ValueError(f'Expected a guide, got: {guide}')

    if guide == limb.base_guide:
        return GuideType.BASE
    try:
        if guide == limb.tip_guide:
            return GuideType.TIP
    except MissingLimbModelAttributeError as e:
        LOGGER.debug(str(e))
    try:
        if guide == limb.up_guide:
            return GuideType.UP
    except MissingLimbModelAttributeError as e:
        LOGGER.debug(str(e))
    return GuideType.SPLIT
# endregion
