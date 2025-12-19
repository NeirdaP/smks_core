from qtpy.QtCore import Signal

from smks_core.src.maya.core.nodes.dag.constants import (
    TYPED_OPTIONAL_TRANSFORMS_TYPES, OPTIONAL_TRANSFORM_TYPES)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout


class TransformTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(MayaXform)

    _menu_name = 'Transform'
    _tooltip = 'Choose transform type'

    def __init__(self):
        super().__init__()
        self._typed_items = TYPED_OPTIONAL_TRANSFORMS_TYPES
        self._items = OPTIONAL_TRANSFORM_TYPES
        self.set_items()
        # self.initialize(0)  # not supported anymore?
