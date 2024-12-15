from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import get_children_limbs


def get_dict(limb: Limb, config: bool = True) -> dict:
    """
    This method generates a hierarchical structure dictionary that
    represents the limb and its children. The structure includes a
    dictionary for the limb and its child limbs, forming a tree-like
    representation.

    Args:
        limb:
        config (optional): Indicates whether to include limb
        configuration data in the structure dictionary (default is True).

    Returns:
        dict: A hierarchical structure dictionary with limb and its
        children.
    """
    children = get_children_limbs(limb)
    children_key = PymonkEnum.CHILDREN_KEY  # 'children' str
    children_dicts_list = [get_dict(_, config) for _ in children]
    limb_dict = {children_key: children_dicts_list}
    if config:
        limb_dict.update(limb.config)
    return {limb.build_type: limb_dict}
