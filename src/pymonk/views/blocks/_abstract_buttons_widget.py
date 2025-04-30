from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AbstractButtonsWidget(QWidget):
    tab_label = 'Guides'

    @staticmethod
    def _get_button(icon):
        return SmartButton(icon=icon, text=None)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.graph = None
        self.buttons_widget = None

        self.export_icn = SmartIcon('save', color='yellow')
        self.import_icn = SmartIcon('load', color='yellow')
        self.print_icn = SmartIcon('print')
        self.preset_icon = SmartIcon('preset')

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.setLayout(layout)
