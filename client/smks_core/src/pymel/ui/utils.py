from typing import List

from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.ui import uv_editor
from smks_core.src.maya.ui.skinning_utils import \
    warn_user_for_non_skinned_items
from smks_core.src.maya.ui.viewports import view_fit
from smks_core.src.pymel.core.nodes import select_items
from smks_core.src.pymel.core.nodes.attributes.utils import reset_item_attrs
from smks_core.src.pymel.core.utils import sort_skinned_and_non_skinned_items
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import measure_elapsed_time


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


@measure_elapsed_time
@undoable
def reset_items_attrs(items, attr_exceptions=()):
    """Reset given items' attributes."""
    if not items:
        return 0
    items_amount = len(items)
    amount = 0

    cmds.progressWindow(
        title='Resetting Attributes...', isInterruptable=True,
        maxValue=items_amount)

    for i, item in enumerate(items):
        cmds.progressWindow(
            edit=True, progress=i, status='Item: {}/{}'.format(
                i, items_amount))
        if reset_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}reset {}/{} item{}.'.format(
        'Successfully ' * (amount > 0), amount, items_amount, 's' * (
            items_amount > 1))
    cmds.progressWindow(endProgress=1)
    LOGGER.info(message)
    cmds.headsUpMessage(message, time=3)
    return amount


def reset_selected():
    reset_items_attrs(cmds.ls(sl=True, type='transform'))
