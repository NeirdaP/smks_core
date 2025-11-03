from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.maya.scene import activate_selection_order_tracking
from smks_core.src.maya.ui import uv_editor
from smks_core.src.maya.ui.messages import display_hud_message
from smks_core.src.maya.ui.viewports import view_fit

from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.projects.JOBS.patches.config import WIRE_NAME
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


def add_geometries_to_wire(geometries, wire=WIRE_NAME):
    plr = plural(geometries, singular_noun='geometry')
    label = f'geometr{plr}'
    dialog = RoundedConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        for geometry in geometries:
            LOGGER.info(f'Adding geometry: {geometry} to wire: {wire}')
            if not isinstance(geometry, Transform):
                raise TypeError(f'Expected Transform, got: {geometry}')
            cmds.deformer(wire, edit=True, frontOfChain=True,
                          g=geometry.name())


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


def activate_selection_order_tracking_and_display_message(
        message: str='Now Tracking The Selection Order...'):
    """Activate Selection Order Tracking."""
    display_hud_message(message)
    activate_selection_order_tracking()
