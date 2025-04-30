from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.maya.scene import activate_selection_order_tracking

from smks_core.src.maya.ui.messages import display_hud_message
from smks_core.src.maya.ui.panels import uv_editor
from smks_core.src.maya.ui.viewports import view_fit


def display_items_uvs(items: list):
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


def track_select_order():
    """Activate Selection Order Tracking."""
    display_hud_message('Now Tracking The Selection Order...')
    activate_selection_order_tracking()
