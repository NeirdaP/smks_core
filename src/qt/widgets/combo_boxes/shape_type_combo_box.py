from smks_core.src.maya.nodes.dag.shapes.constants import SHAPE_TYPES
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import (
    TypeComboBox)


class ShapeTypeComboBox(TypeComboBox):
    """Shape Type"""
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = list(SHAPE_TYPES)
        self.types.insert(0, 'none')
        self.set_items()
