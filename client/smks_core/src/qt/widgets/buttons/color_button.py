# Qt
from qtpy.QtWidgets import QPushButton

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.dag.utils import set_dag_nod_shape_color

# Core - Pymel
from smks_core.src.pymel.core.nodes.selection import get_selected_items
from smks_core.src.pymel.core.nodes.selection import select_items


class ColorButton(QPushButton):
    def __init__(self, dialog, color_name, *args, **kwargs):
        super().__init__(color_name, *args, **kwargs)
        self.color_name = color_name
        self.dialog = dialog
        self.clicked.connect(self._set_item_color)

    def _set_item_color(self):
        """Set Item Color."""
        selected_items = get_selected_items()
        if selected_items:
            for item in selected_items:
                set_dag_nod_shape_color(item, self.color_name)
        select_items([])
        self.dialog.accept()
