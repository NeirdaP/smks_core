from typing import List

from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel, QVBoxLayout, QHBoxLayout, QPushButton

from smks_core.src.smks_utils.python.object_types import check_type
from smks_core.src.qt.dialogs.rounded_dialog import RoundedDialog

from smks_core.src.qt.styles.utils import get_style
from smks_core.src.qt.widgets.buttons.default_buttons import OkButton


class RoundedInfoDialog(RoundedDialog):
    def __init__(self, message: str=None, center=False, parent=None):
        super().__init__(parent=parent)

        # Setup UI
        main_layout = QVBoxLayout()

        # Label
        self.title_label = QLabel('', parent=self)

        label = self._get_label(message, center)

        self._buttons_layout = QHBoxLayout()
        self._add_buttons(self.buttons)

        main_layout.addWidget(self.title_label)
        main_layout.addWidget(label)
        main_layout.addLayout(self._buttons_layout)

        self._set_object_name_and_style(self.__class__.__name__)

        self.setLayout(main_layout)

    # region Properties
    @property
    def font(self):
        return 'bold'

    @property
    def yes_button(self):
        return OkButton(callback=self.accept, parent=self)

    @property
    def buttons(self):
        """Define the list of button instances (displayed horizontally)."""
        return [self.yes_button]
    # endregion

    # Private Methods
    def _get_label(self, message: str, center: bool) -> QLabel:
        check_type(message, str, 'message')
        check_type(center, bool, 'center')

        label = QLabel(message)
        label.setStyleSheet(get_style(q_class='QLabel',
                                      text_color=self.text_color,
                                      font=self.font))
        if center:
            label.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        check_type(label, QLabel, 'label')  # todo - Remove later
        return label

    def _set_object_name_and_style(self, object_name: str):
        self.setObjectName(object_name)
        style = get_style(q_class=f'QDialog#{self.objectName()}',
                         bg_color=self.background_color,
                         text_color=self.text_color, font=self.font)
        self.setStyleSheet(style)

    def _add_buttons(self, buttons: List[QPushButton]):
        for button in buttons:
            self._buttons_layout.addWidget(button)
    # endregion
