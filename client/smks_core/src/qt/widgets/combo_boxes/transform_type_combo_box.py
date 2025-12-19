from smks_core.src.maya.core.nodes.dag.constants import TRANSFORM_TYPES
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import TypeComboBox


class TransformTypeComboBox(TypeComboBox):
    """Transform Type"""
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.types = list(TRANSFORM_TYPES)
        self.types.insert(0, 'none')
        self.set_items()
