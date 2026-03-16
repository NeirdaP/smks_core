from qtpy.QtCore import Signal

from smks_core.src.maya.rigging.constants import RIG_MODE_NAMES
from smks_core.src.maya.core.enums import RigModeName

# Core - Qt
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout


class RigModeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(RigModeName)

    _menu_name = 'Mode'
    _tooltip = 'Choose rig mode'
    
    def __init__(self, label=False):
        super().__init__(label=label)
        self._typed_items = RIG_MODE_NAMES
        self._items = [_.value for _ in self._typed_items]  # get enum value
        self.set_items()
        # self.initialize(0)
