from qtpy.QtCore import Signal

from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.utils import (
    SHAPE_PRESETS)
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout


class ShapePresetComboMenuLayout(ComboMenuLayout):
    """Shape Preset"""
    value_changed = Signal(ShapePreset)

    _menu_name = 'Preset'
    _tooltip = 'Choose shape preset'

    def __init__(self, label=False):
        super().__init__(label=label)
        self._items = list(SHAPE_PRESETS)
        self._typed_items = [ShapePreset(_) for _ in self._items]
        self.set_items()
        # self.initialize(0)
