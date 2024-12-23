from functools import wraps

from smks_core.logging import LOGGER
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.limb_hierarchy_tools import (get_children_limbs,
                                                        get_parent_limb)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


def from_parent_to_children(func):
    """
    Decorator to handle recursive traversal of MayaLimb tree.
    Specifically designed for functions with a part_builder argument.
    """
    @wraps(func)
    def wrapper(limb: MayaLimb, category: Category, *args, **kwargs):
        LOGGER.info(f'limb: {limb}')
        LOGGER.info(f'category: {category}')
        LOGGER.info(f'args: {args}')
        LOGGER.info(f'kwargs: {kwargs}')
        func(limb, category, *args, **kwargs)
        for child in get_children_limbs(limb):
            child.progress.add_handlers(limb.progress.handlers)
            wrapper(child, category)
    return wrapper


def from_child_to_parent(func):
    """
    Decorator to handle recursive traversal from the bottom (current limb) to
    the top (root).
    """
    @wraps(func)
    def wrapper(limb, part_builder):
        func(limb, part_builder)
        parent = get_parent_limb(limb)
        if parent:
            wrapper(parent, part_builder)
    return wrapper