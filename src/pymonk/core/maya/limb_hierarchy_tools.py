from typing import Optional, List

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.limbs.limb import (
    MultipleChildrenLimbsError)

from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    get_parent_limb_model, get_limb_model_children)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.object_types import check_type


def get_children_limbs(limb: MayaLimb):
    LOGGER.info(f'Getting children limbs from limb: {limb}')
    children = []
    for _ in limb.children_maya_limb_models:
        child_limb = get_maya_limb_from_model(_)
        LOGGER.info(f'child_limb: {child_limb}')
        children.append(child_limb)
    return children
    # return [get_maya_limb_from_model(_) for _ in  #tmp debug
    #         limb.children_maya_limb_models]

def is_only_child(limb: MayaLimb):
    parent_limb = get_parent_limb(limb)
    children = get_children_limbs(parent_limb)
    amount = len(children)
    if not amount == 1:
        LOGGER.info(f'parent limb: {parent_limb} has {amount} children: '
                    f'{children}.')
        return False
    return True


def get_children_limbs_recursive(limb: MayaLimb):
    children = get_children_limbs(limb)
    for child in children:
        children.extend(get_children_limbs_recursive(child))
    return children


def get_parent_limb(limb: MayaLimb):
    parent_model = get_parent_limb_model(limb.model)
    if parent_model is None:
        return None
    # limb_type = get_limb_type_from_limb_model(parent_model)
    # if limb_type is None:
    #     limb_type = MayaLimb
    #
    # parent_limb_instance = limb_type(parent_model)
    # return parent_limb_instance
    return get_maya_limb_from_model(parent_model)


def get_hierarchy_sum(limb: MayaLimb):
    children_models = get_limb_model_children(f'{limb.model}', ad=True)
    sum_children = len(children_models)
    check_type(sum_children, int)
    return sum_children + 1


def get_dict(limb: MayaLimb, config: bool = True) -> dict:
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


def get_child_of_type(limb: MayaLimb, limb_type: str) -> Optional[MayaLimb]:
    children_of_type = get_children_of_type(limb, limb_type, recursive=True)
    amount = len(children_of_type)
    if not amount:
        return None
    if amount == 1:
        return children_of_type[0]
    raise MultipleChildrenLimbsError(f'Expected a single child of type: '
                                     f'{limb_type}, got: '
                                     f'{children_of_type}.')


def get_child_of_types(limb: MayaLimb, limb_types: List[str]) -> MayaLimb:
    children_of_type = []
    for limb_type in limb_types:
        child_of_type = get_child_of_type(limb, limb_type)
        if child_of_type:
            children_of_type.append(child_of_type)
    amount = len(children_of_type)
    if amount == 1:
        return children_of_type[0]
    raise MultipleChildrenLimbsError(f'Expected a single child of types: '
                                     f'{limb_types}, got: '
                                     f'{children_of_type}.')


def get_children_of_type(limb: MayaLimb, limb_type,
                         recursive: bool=False) -> List[MayaLimb]:
    children = get_children_limbs(limb)
    children_of_type = [_ for _ in children if _.type == limb_type]
    if children_of_type:
        return children_of_type
    if recursive:
        for child in children:
            children_of_type += get_children_of_type(child, limb_type,
                                                     recursive=recursive)
        return children_of_type
