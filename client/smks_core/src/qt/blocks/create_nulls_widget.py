"""Create Nulls Ui Module."""
# Qtpy
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout
from qtpy.QtCore import Signal

import smks_core.src.pymel.core.nodes.utils
# Core - Maya
from smks_core.src.pymel.core.utils import \
    add_cancel_null_parents_to_selected_transforms

# Core - Qt
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CreateNullsWidget(QWidget):
    """Create Nulls."""
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        # Qt ------------------------------------------------------------------
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)
        # main_layout.setSpacing(0)

        create_nulls_btn = SmartButton(icon=SmartIcon('transform'),
                                       signal=self.create_nulls_clicked)

        create_cancel_nulls_btn = SmartButton(
                icon=SmartIcon('cancel_transform'),
                signal=self.create_cancel_nulls_clicked)
        for button in (create_nulls_btn, create_cancel_nulls_btn):
            h_layout.addWidget(button)
        self.layout().addLayout(h_layout)

    def set_controller(self, controller):
        """
        TODO - Use Signals instead of set_controller method
        Has been replaced with signals:
        - create_nulls_clicked
        - create_cancel_nulls_clicked
        """
        raise DeprecationWarning('Please connect signals instead')
        create_nulls_btn.subscribe(
                smks_core.src.pymel.core.nodes.utils.add_null_parents_to_selected_transforms)
        create_cancel_nulls_btn.subscribe(
                add_cancel_null_parents_to_selected_transforms)
