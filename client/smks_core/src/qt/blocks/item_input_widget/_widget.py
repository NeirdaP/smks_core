"""Holders Module."""
from qtpy.QtGui import QIcon
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QGridLayout, QLineEdit, QLabel

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class _ItemInputWidget(QWidget):
    """
    SmartHolder.

    Defines a set of QT Widgets that allows user to hold a specific object.
    """
    button_clicked = Signal()

    def __init__(self, label=None, button_left: bool=False, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QGridLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Button
        self.button = SmartButton(text='<<<', parent=self)
        self.button.clicked.connect(self.button_clicked.emit)

        # Line
        self.line = QLineEdit('', parent=self)

        btn_col = 0 if button_left else 2
        label_col = 2 if button_left else 0

        main_layout.addWidget(self.button, 0, btn_col)
        main_layout.addWidget(self.line, 0, 1)

        # Label
        if label is None:
            self._label = 'Item'

        self._label = QLabel(parent=self)
        self._label.setText(label)
        main_layout.addWidget(self._label, 0, label_col)

        self.setLayout(main_layout)

    @property
    def _tooltip_widgets(self) -> list:
        return [_f for _f in (self._label, self.line) if _f]

    def set_icon(self, icon: QIcon):
        self.button.setText('')
        self.button.setIcon(icon)

    def set_tool_tip(self, tooltip: str):
        LOGGER.info(f'Setting tooltip: {tooltip}')
        for widget in self._tooltip_widgets:
            widget.setToolTip(tooltip)

    def set_button_tool_tip(self, tooltip: str):
        self.button.setToolTip(tooltip)

    def set_text(self, text: str):
        LOGGER.info(f'Setting text: {text}')
        self.line.setText(text)
