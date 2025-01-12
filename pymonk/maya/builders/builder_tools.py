import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.display import get_rgb_code_from_name
from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.maya.shaders import create_shader
from smks_core.pymonk.enums.guides_enum import GuideType
from smks_core.pymonk.exceptions.limbs.guides import TipGuideError
from smks_core.pymonk.maya.builders.enums import GuideColors, GuideSides
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr


def set_follower_display(parent_tip_guide: Transform):
    """
    Define given parent_tip_guide as a follower, which means that user
    won't able to directly interact with it.
    Args:
        parent_tip_guide: parent limb's tip_guide.

    Raises:
        TipGuideError: if parent_tip_guide is not a tip_guide.
    """
    if not is_tip_guide(parent_tip_guide):
        raise TipGuideError(f'Expected a tip guide, got: '
                            f'{parent_tip_guide}')

    initial_value = parent_tip_guide.radius.get()
    parent_tip_guide.radius.set(initial_value * .5)
    for shape in parent_tip_guide.getShapes():
        shape.overrideEnabled.set(1)
        shape.overrideDisplayType.set(2)


def is_tip_guide(item: Transform) -> bool:
    """
    Check the source connections from the limb_part_label attribute and
    verify that it's plugged into a tip_guide attribute.
    Args:
        item: item to verify as a tip_guide.

    Returns: True if connected to a tip_guide attribute.
    """
    connections = pm.listConnections(item.limb_part_label, s=True, d=False,
                                     p=True)
    return connections[0].attrName() == LimbAttribute.TIP_GUIDE

def create_guide_shader(core_name, color):
    shader_name = f'{core_name}_guide_lambert'
    guide_shader, guide_shading_engine = create_shader(shader_type='lambert',
                                                       shader_name=shader_name,
                                                       use_existing=True)
    guide_shader.incandescence.set(get_rgb_code_from_name(color))
    guide_shader.transparency.set([1, 1, 1])
    return shader_name


def get_guide_color_from_type(guide_type: str) -> str:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_type: guide type name (base, split, up or tip)

    Returns:
        Color name.
    """
    guide_colors = {GuideType.BASE : GuideColors.BASE,
                    GuideType.TIP  : GuideColors.TIP,
                    GuideType.UP   : GuideColors.UP,
                    GuideType.SPLIT: GuideColors.SPLIT}
    return guide_colors.get(guide_type)


def get_guide_color_from_side(guide_side: str) -> str:
    """
    Get a guide color based on guide's function in the guide hierarchy
    (base, tip, up or split)
    Args:
        guide_side: guide side name

    Returns:
        Color name.
    """
    guide_colors = {
        GuideSides.CENTER: GuideColors.BASE,
        GuideSides.LEFT  : GuideColors.LEFT,
        GuideSides.RIGHT : GuideColors.RIGHT}
    return guide_colors.get(guide_side)


