from smks_core.src.maya.decorators import undoable
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


@undoable
def delete_limb_guides(limb):
    limb.guides.delete()


def delete_limb_guides_recursive(limb: MayaLimb):
    children = get_children_limbs(limb)
    for child in children:
        delete_limb_guides_recursive(child)
    delete_limb_guides(limb)
