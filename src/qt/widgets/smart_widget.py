from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SmartWidget(QWidget):

    def get_button(self, icon_name: str, signal: Signal):
        """Return a SmartButton with connected signal"""
        icon = SmartIcon(icon_name)
        button = SmartButton(icon=icon, parent=self)
        button.clicked.connect(signal.emit)
        return button

    def __repr__(self):
        return self.__class__.__name__
