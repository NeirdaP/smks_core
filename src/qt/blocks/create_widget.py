from qtpy.QtCore import Signal
from qtpy.QtWidgets import QGridLayout, QWidget, QVBoxLayout, QGroupBox

from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import SnapItemsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .display_widget import DisplayWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    .rivets_widget import RivetsWidget
from smks_core.src.qt.blocks._create_from_loops_widget import (
    CreateFromLoopsWidget)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ButtonsLayout(QWidget):
    create_dag_nodes_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QGridLayout())

        create_button = SmartButton()
        create_button.clicked.connect(self.create_dag_nodes_clicked.emit)

        create_multiple_button = SmartButton()
        create_multiple_button.clicked.connect(
                self.create_multiple_dag_nodes_clicked.emit)

        settings = (
            (create_button, 5, -1),
            (self._create_multiple, 5, -1),
        )
        for column, (callback, stretch_value, label) in enumerate(settings):
            button = SmartButton(callback, label=label)
            self.layout().addWidget(button, 0, column)
            self.layout().setColumnStretch(column, stretch_value)


class CreateWidget(QWidget):
    """Create Items."""
    def __init__(self, parent=None):
        """Initialize Constructor."""
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()
        settings = (
            ('Create', ButtonsLayout),
            ('Snap', SnapItemsWidget),
            ('Display', DisplayWidget),
            ('Rivet', RivetsWidget),
            ('Loops', CreateFromLoopsWidget),
        )
        for i, (group_name, widget) in enumerate(settings):
            label = QGroupBox(group_name)
            grid_layout.addWidget(label, i, 0)
            grid_layout.addWidget(widget(), i, 1)
        self.layout().addLayout(grid_layout)
