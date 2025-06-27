from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)


def _get_best_left_handed_guide_parent(parent: MayaLimb, root: MayaRootLimb):
    if parent and parent.is_valid_left_handed:
        return parent.base_guide
    return root.left_handed_guides_grp


def _get_best_right_handed_guide_parent(parent: MayaLimb, root: MayaRootLimb):
    if parent:
        return parent.base_guide
    return root.guides_grp


def get_best_parent_limb_guide(limb, parent, root):
    LOGGER.info(f'Getting parent_limb_guide for: {limb}')
    if limb.is_valid_left_handed:
        g_parent = _get_best_left_handed_guide_parent(parent, root)
    else:
        g_parent = _get_best_right_handed_guide_parent(parent, root)
    LOGGER.info(f'g_parent: {g_parent}')
    return g_parent
