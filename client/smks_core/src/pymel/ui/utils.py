from typing import List

from pymel.core.nodetypes import Transform

from smks_core.src.maya.ui import uv_editor
from smks_core.src.maya.ui.skinning_utils import \
    warn_user_for_non_skinned_items
from smks_core.src.maya.ui.viewports import view_fit
from smks_core.src.pymel.core.nodes import select_items
from smks_core.src.pymel.core.utils import sort_skinned_and_non_skinned_items


def get_only_skinned_items_and_warn_if_not_all(
        items: List[Transform]) -> List[Transform]:
    """
    Filter given items list to return only those whose shapes are directly
    deformed by a skinCluster node.
    Call a confirm dialog to warn user if not all given items are skinned.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned, non_skinned = sort_skinned_and_non_skinned_items(items)
    if non_skinned:
        warn_user_for_non_skinned_items(non_skinned, items)
    return skinned


def display_items_uvs(items: list[str]):
    """
    Fit maya viewport to show given items, display uv editor and then
    select items.
    Args:
        items:

    Returns:

    """
    view_fit(items)
    uv_editor()
    select_items(items)
