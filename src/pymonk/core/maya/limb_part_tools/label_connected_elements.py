from pymel.core.nodetypes import Transform

from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


def get_label_connected_item(limb: MayaLimb, label_attribute: str,
                             recursive: bool=None) -> Transform:
    """
    Recursively return the first element that is connected to given
    pymel_limbs label attribute, starting from given pymel_limbs,
    up to every parent limbs.
    Args:
        limb:
        label_attribute: label attribute name
        recursive: defaults to True.

    Returns:
        Node connected to given label attribute if any.

    """
    if recursive is None:
        recursive = True

    # element = self.get_element(label_attribute)
    element = limb.elements.get_single(label_attribute)
    if element:
        return element
    if recursive:
        parent = get_parent_limb(limb)
        return get_label_connected_item(parent, label_attribute, recursive)
