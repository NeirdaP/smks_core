from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_recursive_decorators \
    import from_parent_to_children
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def set_limb_level_of_detail(limb: MayaLimb, level):
    """
    Set the level of detail for the display attributes of the current limb.

    Args:
        limb:
        level: The level of detail.

    Returns:
        None.

    Raises:
        ValueError: If the level is not between 1 and 3.
    """
    assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
    level_0_attributes = (None,)
    level_1_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,)
    level_2_attributes = (LimbAttribute.BEND_ANIMS_DISPLAY,
                          LimbAttribute.MICRO_ANIMS_DISPLAY)
    visible_attributes = (level_0_attributes, level_1_attributes,
                          level_2_attributes)[level]
    for attribute_name in level_2_attributes:
        try:
            attribute = limb.attribute.get(attribute_name)
            state = attribute_name in visible_attributes
            attribute.set(state)
        except MissingLimbModelAttributeError as e:
            pass


@from_parent_to_children
def set_level_of_detail_recursively(limb: MayaLimb, level):
    """
    Set the level of detail for the display attributes of the given limb and
    all of its children.

    Args:
        limb:
        level: The level of detail.

    Returns:
        None.

    Raises:
        ValueError: If the level is not between 1 and 3.
    """
    set_limb_level_of_detail(limb, level)
