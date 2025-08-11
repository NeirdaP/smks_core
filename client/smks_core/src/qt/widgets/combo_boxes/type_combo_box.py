from smks_core.src.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class TypeComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = []

    def set_items(self):
        self.items = list(self.types)
        self.clear()
        for item in self.items:
            self.addItem(self.get_icon(item), item.capitalize())
