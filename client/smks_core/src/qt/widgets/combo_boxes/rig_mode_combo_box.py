# Core - Maya
from smks_core.src.maya.core.enums import RigMode

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import TypeComboBox


class RigModeComboBox(TypeComboBox):
    """Rig Mode"""
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = list(RigMode)
        self.types.insert(0, 'none')
        self.set_items()
