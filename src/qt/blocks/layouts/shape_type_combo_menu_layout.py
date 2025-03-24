from qtpy.QtCore import Signal

from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(MayaShapeType)

    _menu_name = 'Shape'
    _tooltip = 'Choose shape type'

    def __init__(self):
        super().__init__()
        self._typed_items = [_ for _ in MayaShapeType]
        self._items = [_.value for _ in self._typed_items]
        self._add_none_choice()
        self.set_items()
        # self.initialize(0)  # not supported anymore
