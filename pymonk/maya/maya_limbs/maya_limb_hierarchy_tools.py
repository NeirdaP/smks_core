from typing import Optional
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import (
    parent_limb_models, get_parent_limb_model)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_limb_model)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def parent_limb(limb: MayaLimb, parent: MayaLimb):
    parent_limb_models(limb.model, parent.model)


def get_parent_limb(limb: MayaLimb) -> Optional[MayaLimb]:
    parent_model = get_parent_limb_model(limb.model)
    if parent_model is None:
        return None
    limb_type = get_limb_type_from_limb_model(parent_model)
    if limb_type is None:
        limb_type = MayaLimb

    parent_limb_instance = limb_type(parent_model)
    return parent_limb_instance


def recursively_get_root_limb(limb: MayaLimb) -> MayaRootLimb:
    """

    Args:
        limb:

    Returns:
        highest limbs of type root of the chain (Bottom-up method).
    """
    check_type(limb, MayaLimb, 'limb')
    if limb.is_root:
        assert get_parent_limb(limb) is None
        return MayaRootLimb(limb.model)
    parent = get_parent_limb(limb)
    return recursively_get_root_limb(parent)
