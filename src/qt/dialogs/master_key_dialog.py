from qtpy.QtWidgets import (QVBoxLayout)

from smks_core.src.qt.blocks.display_type_widget import DisplayTypeWidget
from smks_core.src.qt.blocks.history_widget import HistoryWidget
from smks_core.src.qt.blocks.lock_node_widget import LockNodeWidget
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MaterKeyWidget(MayaWidget):
    """Create MAster Key tool box."""

    ui_name = 'Master Key'

    def __init__(self):
        """Constructor."""
        super().__init__()

        # Qt
        self.setWindowIcon(SmartIcon('key', color='yellow'))
        self.setLayout(QVBoxLayout())
        for widget in (DisplayTypeWidget, LockNodeWidget, HistoryWidget):
            self.layout().addWidget(widget())
