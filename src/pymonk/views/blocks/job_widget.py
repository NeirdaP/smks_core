from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel,
                            QPushButton)

from smks_core.src.logging.utils import get_
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class JobWidget(QWidget):
    """
    Custom QDialog with a status label widget and a property to control it.

    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        label_layout = QVBoxLayout()
        self.start_status_label = QLabel()
        self.end_status_label = QLabel()
        self._valid_icon = SmartIcon('check', color='green')
        self._waiting_icon = SmartIcon('time', color='yellow')
        self.icon_button = QPushButton()
        self.icon_button.setEnabled(False)

        label_layout.addWidget(self.start_status_label)
        label_layout.addWidget(self.end_status_label)

        self.layout().setColumnStretch(0, True)
        self.layout().setColumnStretch(1, False)
        self.layout().addLayout(label_layout, 0, 0)
        self.layout().addWidget(self.icon_button, 0, 1)

    @property
    def start_status(self):
        return self.start_status_label.text()

    @start_status.setter
    def start_status(self, new_status: str):
        self.start_status_label.setText(new_status)

    @property
    def end_status(self):
        return self.start_status_label.text()

    @end_status.setter
    def end_status(self, new_status: str):
        self.end_status_label.setText(f'{get_(1)}{new_status}')

    def set_state(self, state):
        if state:
            self.icon_button.setIcon(self._valid_icon)
        else:
            self.icon_button.setIcon(self._waiting_icon)

    def start_job(self, status):
        self.start_status = status
        self.set_state(False)

    def end_job(self, status):
        self.end_status = status
        self.set_state(True)
