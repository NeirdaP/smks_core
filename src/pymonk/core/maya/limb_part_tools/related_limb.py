from typing import Optional

from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_related_limb_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_related_limb(limb_part_node: str) -> Optional[MayaLimb]:
    """

    Args:
        limb_part_node: node supposedly connected to a limb.

    Returns:
        Related limb name

    Raises:
        TooManyLimbsError: if more than one related limb is identified

    """

    related_limb_model = get_related_limb_model(limb_part_node)
    return get_maya_limb_from_model(related_limb_model)
