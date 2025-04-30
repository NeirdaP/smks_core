from PySide2.QtWidgets import QWidget, QHBoxLayout

from smks_core.src.maya.nodes.utils import lock_nodes
from smks_core.src.maya.pymel_scene._selection import get_selected_items
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LockNodeWidget(QWidget):
    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.setLayout(QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        for callback, icon_name, icon_color in (
                [self._lock_nodes, 'lock', 'red'],
                [self._unlock_nodes, 'unlock', 'light green']):
            self.layout().addWidget(
                SmartButton(callback, icon=SmartIcon(icon_name,
                                                     color=icon_color)))

    @show_error_dialog
    def _lock_nodes(self):
        lock_nodes(get_selected_items(), True)

    @show_error_dialog
    def _unlock_nodes(self):
        lock_nodes(get_selected_items(), False)
