from qtpy.QtCore import Qt
from qtpy.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout

from smks_core.src.qt.styles.utils import get_style
from smks_core.src.qt.widgets.buttons.default_buttons import (OkButton,
                                                              CancelButton)


class  AbstractDialog(QDialog):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setModal(True)

        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        name = 'CustomDialog'
        self.setObjectName(name)
        new_style = get_style(q_class=f'QDialog#{name}', font='bold')
        # self.setStyleSheet(new_style)
        self.setAttribute(Qt.WA_StyledBackground)

        self.setLayout(QVBoxLayout())

        # Buttons Layout ------------------------------------------------------
        self.buttons_layout = QHBoxLayout()

        self.accept_button = OkButton(self.accept)
        self.reject_button = CancelButton(self.reject)

        self.buttons_layout.addWidget(self.accept_button)
        # ---------------------------------------------------------------------
