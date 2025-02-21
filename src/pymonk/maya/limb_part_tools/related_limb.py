from typing import Optional

from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_tools import \
    get_related_limb_model
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.maya.maya_limbs.maya_limb_type_registry import \
    get_limb_type_from_limb_model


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
    limb_type = get_limb_type_from_limb_model(related_limb_model)
    return limb_type(related_limb_model)
