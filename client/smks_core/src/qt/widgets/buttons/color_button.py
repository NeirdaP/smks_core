# Qt
from qtpy.QtWidgets import QPushButton

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.dag.shapes.colors.utils import set_color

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
        LOGGER.info('self.color_name: {}'.format(self.color_name))

        selected_items = get_selected_items()

        if selected_items:
            for item in selected_items:
                set_color(item, self.color_name)
            LOGGER.debug(f"Succesfully set '{self.color_name}' color on "
                         f"{len(selected_items)} selected items.")
        select_items([])
        self.dialog.accept()
