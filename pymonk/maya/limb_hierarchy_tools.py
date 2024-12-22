from typing import Optional

from smks_core.pymonk.maya.limb_type_tools import get_maya_limb_from_model
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import (
    get_parent_limb_model, get_limb_model_children)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_limb_model)
from smks_core.python.object_types import check_type


def get_children_limbs(limb: MayaLimb):
    return [get_maya_limb_from_model(_) for _ in
            limb.children_maya_limb_models]


def get_children_limbs_recursive(limb: MayaLimb):
    children = get_children_limbs(limb)
    for child in children:
        children.extend(get_children_limbs_recursive(child))
    return children


def get_parent_limb(limb: MayaLimb) -> Optional[MayaLimb]:
    parent_model = get_parent_limb_model(limb.model)
    if parent_model is None:
        return None
    limb_type = get_limb_type_from_limb_model(parent_model)
    if limb_type is None:
        limb_type = MayaLimb

    parent_limb_instance = limb_type(parent_model)
    return parent_limb_instance


def get_hierarchy_sum(limb: MayaLimb):
    children_models = get_limb_model_children(f'{limb.model}', ad=True)
    sum_children = len(children_models)
    check_type(sum_children, int)
    return sum_children + 1
