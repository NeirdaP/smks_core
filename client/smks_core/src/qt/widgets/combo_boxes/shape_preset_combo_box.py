# Core - Maya
from smks_core.src.maya.rigging.constants import DEFAULT_CONTROLLER

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import TypeComboBox
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ShapePresetComboBox(TypeComboBox):
    """Shape Preset"""
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = shapes_get_ordered_shapes_list(DEFAULT_CONTROLLER)
        self.set_items()

    def get(self):
        value = self.currentText()
        return value
