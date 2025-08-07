from qtpy.QtCore import Signal

from smks_core.src.maya.naming_conventions.constants import (
    NAMING_CONVENTION_NAMES)
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(NamingConventionName)

    _menu_name = 'Naming'
    _tooltip = 'Choose naming convention'

    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return SmartIcon(_type, color='yellow')
        return SmartIcon(_type)

    def __init__(self, label=False):
        super().__init__(label=label)
        self._typed_items = NAMING_CONVENTION_NAMES
        self._items = [_.value for _ in self._typed_items]
        self.set_items()
        # self.initialize(0)
