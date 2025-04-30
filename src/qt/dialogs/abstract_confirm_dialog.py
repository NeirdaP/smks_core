from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel

from smks_core.src.python.object_types import check_type
from smks_core.src.qt.dialogs.rounded_dialog import RoundedDialog
from smks_core.src.qt.styles.utils import get_style


class AbstractConfirmDialog(RoundedDialog):
    def __init__(self, message: str=None, center=False, parent=None):
        super().__init__(parent=parent)

        # Label
        self.title_label = QLabel('')

        label = self._get_label(message, center)

        self.layout().addWidget(self.title_label)
        self.layout().addWidget(label)
        self.layout().addLayout(self._buttons_layout)
        self._set_object_name_and_style(self.__class__.__name__)

    @property
    def font(self):
        return 'bold'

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
