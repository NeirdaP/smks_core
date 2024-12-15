from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_hierarchy_tools import (
    get_parent_limb)


def limb_is_followed(limb) -> bool:
    parent = get_parent_limb(limb)
    if parent:
        return is_followed_by(limb, parent)
    return False


def get_edge_color(limb: MayaLimb) -> str:
    if limb_is_followed(limb):
        return PymonkEnum.YELLOW
    return PymonkEnum.GREY


def is_followed_by(limb: MayaLimb, parent: MayaLimb) -> bool:
    """
    Args:
        limb: Limb instance
        parent: Limb instance

    Returns:
        True if limb follows self, or False.
    """
    return f'{limb.model}' in parent.follower_names
