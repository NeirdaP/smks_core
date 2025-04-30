from qtpy.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton)

from smks_core.src.maya.rigging.smart_create import Mode
from smks_core.src.python.functions import (get_nice_name_from_function,
                                            get_tool_tip_from_function)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class CreationModeDialog(QDialog):
    """Selection Dialog."""

    def __init__(self, amount, parent=None):
        """."""
        super().__init__(parent=parent)

        # self.setModal(True)

        layout = QVBoxLayout()

        label_layout = QHBoxLayout()

        amount_label = QLabel(str(amount))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        plural = ' is'
        if amount > 1:
            plural = 's are'

        label = QLabel(f'item{plural} currently selected.')
        question_label = QLabel('What do you want to do about the selection?')

        label_layout.addStretch()
        label_layout.addWidget(amount_label)
        label_layout.addWidget(label)
        label_layout.addStretch()

        question_layout = QHBoxLayout()
        question_layout.addStretch()
        question_layout.addWidget(question_label)
        question_layout.addStretch()

        callbacks = ((self.ignore_selection, 'lightblue'),
                     (self.create_at_center, 'lime'),
                     (self.create_for_each, 'yellow'),
                     (self.cancel, 'tomato'))
        h_layout = QHBoxLayout()
        for callback, color in callbacks:
            label = get_nice_name_from_function(callback)
            button = SmartButton(text=label, parent=self)
            button.clicked.connect(callback)
            button.setToolTip(get_tool_tip_from_function(callback))
            button.setStyleSheet('QPushButton {color: %s}' % color)
            h_layout.addWidget(button)

        layout.addLayout(label_layout)
        layout.addLayout(question_layout)
        layout.addLayout(h_layout)
        self.setLayout(layout)

    def ignore_selection(self):
        """Ignore Selection and create a single item at the World's center."""
        self.done(Mode.IGNORE_SELECTION_MATRICES.value)

    def create_at_center(self):
        """Create a single item at the center of all selected items."""
        self.done(Mode.CREATE_AT_CENTER_MATRICES.value)

    def create_for_each(self):
        """
        Create and place one new item for each of the currently selected items.
        """
        self.done(Mode.CREATE_FOR_EACH_MATRICES.value)

    def cancel(self):
        """Cancel items creation."""
        self.reject()
