from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import get_children_limbs


def add_limb_handler(limb, handler, recursive: bool = None):
    if recursive is None:
        recursive = True

    limb.progress.add_handler(handler)

    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            child.progress.add_handler(handler)