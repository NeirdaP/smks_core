from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget

from smks_core.src.pymonk.views.widgets.mirror_direction_radio_button_layout\
    import MirrorDirectionRadioButtonLayout
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class AbstractFooterWidget(QWidget):
    select_additional_anims_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self._select_additional_anims_btn = SmartButton(
                icon='select', signal=self.select_additional_anims_clicked,
                parent=self)

        self._mirror_direction_radio_button_layout = (
            MirrorDirectionRadioButtonLayout())
