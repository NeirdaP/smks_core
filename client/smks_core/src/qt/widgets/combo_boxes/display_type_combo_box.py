# Core - Maya
from smks_core.src.maya.core.nodes.attributes.constants import DISPLAY_TYPES

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import TypeComboBox
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class DisplayTypeComboBox(TypeComboBox):
    """Rig Mode"""
    @staticmethod
    def get_icon(_type):
        return SmartIcon(f'{_type.lower()}_display')

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = list(DISPLAY_TYPES)
        self.set_items()

    def get(self):
        value = self.currentIndex()
        return value
