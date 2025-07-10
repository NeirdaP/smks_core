from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QWidget

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LimbsButtonsWidget(QWidget):

    change_limb_type_clicked = Signal()
    parent_limbs_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    delete_selected_limbs_clicked = Signal()
    add_limb_geometries_on_selected_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [
            ('add', self.add_child_limb_on_selected_clicked,
                    'Add a child limb to the currently selected limb(s)'),

            ('change_type', self.change_limb_type_clicked,
             'Change selected Limb Type'),

            (SmartIcon('parent', color='yellow'),
             self.parent_limbs_clicked, 'Parent selected limbs'),

            ('delete', self.delete_selected_limbs_clicked,
             'Delete selected limbs'),

            ('geometry', self.add_limb_geometries_on_selected_clicked,
             'Add selected geometries as limb geometries to selected limb'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
