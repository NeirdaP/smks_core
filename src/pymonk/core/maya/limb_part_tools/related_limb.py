from typing import Optional

from smks_core.src.logging.singletons import LOGGER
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


def get_inverse_scale_from_transform(transform: str):
    """
    Some joints need to propagate their parent's scale while others do not.
    Args:
        transform:

    Returns:
        False if given transform is a stretch_skin and True otherwise.
    """
    parent_limb = get_related_limb(transform)
    LOGGER.info(f'transform: {transform}')
    parent_stretch_skin = str(parent_limb.stretch_skin)
    LOGGER.info(f'parent_stretch_skin: {parent_stretch_skin}')
    inverse_scale = transform != parent_stretch_skin
    LOGGER.info(f'inverse_scale: {inverse_scale}')
    return inverse_scale
