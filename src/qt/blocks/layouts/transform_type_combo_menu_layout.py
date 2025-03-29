from qtpy.QtCore import Signal

from smks_core.src.maya.nodes.xforms.cmds import (
    TYPED_OPTIONAL_TRANSFORMS_TYPES)
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout


class TransformTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(MayaXform)

    _menu_name = 'Transform'
    _tooltip = 'Choose transform type'

    def __init__(self):
        super().__init__()
        self._typed_items = list(TYPED_OPTIONAL_TRANSFORMS_TYPES)
        self._items = [_.value for _ in self._typed_items
                       if _]
        self._add_none_choice()
        self.set_items()
        # self.initialize(0)  # not supported anymore?
