from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    parent_limb_models)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.python.object_types import check_type


def parent_limb(limb: MayaLimb, parent: MayaLimb):
    parent_limb_models([f'{limb.model}', f'{parent.model}'])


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
