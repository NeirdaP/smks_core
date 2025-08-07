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


def lock_rig(self):
    self.log.info('Locking Rig...')
    items_to_lock = pm.ls('*_null', '*_grp', '*_msh', r=True,
                          type='transform')
    if items_to_lock:
        self.log.info(f'Locking {len(items_to_lock)} nulls and '
                      f'{len(items_to_lock)} grps...')
        for transform in items_to_lock:
            self.log.info(f'Locking {transform}\'s attrs...')
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{transform}.{channel}{axis}')
            for attr in attrs:
                try:
                    # print(f'Locking attr: {attr}...')
                    lock_attributes((attr, ), lock=True)
                except RuntimeError as e:
                    self.log.error(f'{e}')