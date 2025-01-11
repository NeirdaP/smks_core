from typing import List, Optional

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.nodes.dag.hierarchy import parent_locked_transforms
from smks_core.maya.nodes.tools import (ensure_node_is_unlocked,
                                        ensure_nodes_are_unlocked,
                                        restore_node_lock_states)
from smks_core.pymonk.exceptions.limb_models import MayaLimbModelParentError
from smks_core.pymonk.exceptions.limbs.hierarchy import ParentingError
from smks_core.pymonk.maya.constants import ID_TYPE
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limb_models.get import (is_limb_model,
                                                        get_maya_limb_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.python.object_types import check_type


def get_limb_model_children(limb_model_name: str, ad: bool=None) -> List[str]:
    """
    Args:
        limb_model_name: Name of the limb_model to get children from.
        ad: Set to True to get all descendants.

    Returns:
        List of children limb_model names.
    """
    if ad is None:
        ad = False
    relatives = cmds.listRelatives(limb_model_name, type=ID_TYPE,
                                   children=True, ad=ad) or []
    return relatives


def parent_limb_models(limb_models: List[str]):
    amount = len(limb_models)
    if amount < 2:
        raise ParentingError(f'Expected at least two limbs selected to '
                             f'perform parenting, got {amount} {limb_models}.')
    parent_locked_transforms(limb_models)


def get_parent_limb_model(
        limb_model: MayaLimbModel) -> Optional[MayaLimbModel]:

    check_type(limb_model, MayaLimbModel, 'model')

    parent_relatives = cmds.listRelatives(f'{limb_model}', type=ID_TYPE,
                                          p=True)
    if parent_relatives:
        parent_limb_model = [parent for parent in parent_relatives if
                             is_limb_model(parent)]
        if len(parent_limb_model) == 1:
            return get_maya_limb_model(parent_limb_model[0])
        elif len(parent_limb_model) > 1:
            raise IndexError(f'Expected only one parent models for '
                             f'{limb_model}, got {parent_limb_model}.')

    # Return None explicitly if no valid parent models are found
    return None


def get_children_limb_models(limb_model: MayaLimbModel) -> List[MayaLimbModel]:

    check_type(limb_model, MayaLimbModel, 'model')

    children_relatives = cmds.listRelatives(f'{limb_model}', type=ID_TYPE,
                                            children=True)
    if children_relatives:
        return [get_maya_limb_model(_) for _ in children_relatives
                if is_limb_model(_)]


def get_max_global_index(limb_model: str) -> int:
    """
    Return the highest index among limbs and its children's global index
    value.
    Args:
        limb_model: Maya limb Model

    Returns:
        the highest global_index found in limbs and all of its children.
    """
    global_index = cmds.getAttr(f'{limb_model}.{LimbAttribute.GLOBAL_INDEX}')
    indexes = [global_index, ]
    for child in get_limb_model_children(limb_model):
        indexes.append(get_max_global_index(child))
    return max(indexes)


def get_min_global_index(root_model: str) -> int:
    children = get_limb_model_children(root_model, ad=True)
    return len(children)


def get_next_global_index(root_model: str=None) -> int:
    """
    Args:
        root_model:

    Returns:
        Next available global index based on given root_model's hierarchy.
    """
    if root_model is None:
        return 0
    min_global_index = get_min_global_index(root_model)
    max_global_index = get_max_global_index(root_model)
    if max_global_index < min_global_index:
        raise IndexError(f'Expected a minimum global index of '
                         f'{min_global_index}, got {max_global_index}')
    return max_global_index + 1


def _check_initial_parent(limb_model: MayaLimbModel,
                          parent_model: MayaLimbModel):
    """
    Args:
        limb_model:
        parent_model:

    Raises:
        MayaLimbModelParentError: if given parent_model is already a parent
        of limb_model.

    """
    parent_limb_model = get_parent_limb_model(limb_model)
    LOGGER.info(f'parent_limb_model: {parent_limb_model}')

    if parent_limb_model == parent_model:
        LOGGER.info(f'initial_parent_model: {parent_limb_model} == '
                    f'parent_model: {parent_model}')
        raise MayaLimbModelParentError(f'limb_model: {limb_model} is already '
                                       f'parented to parent_model: '
                                       f'{parent_model}')
