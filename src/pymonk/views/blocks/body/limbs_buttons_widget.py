from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QWidget

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LimbsButtonsWidget(QWidget):

    change_limb_type_clicked = Signal()
    parent_limbs_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        # update_pymel_limbs_icon = SmartIcon('update2', color='yellow')
        # change_limb_type_icon = SmartIcon('change_type')
        #
        # # Preset Layout ------------------------------------------------------
        # preset_layout = QHBoxLayout()
        # select_and_apply_preset_btn = SmartButton(
        #         icon=self.preset_icon,
        #         signal=self.select_and_apply_preset_clicked, parent=self)
        #
        # export_preset_btn = SmartButton(icon=self.export_icn,
        #                                 signal=self.export_preset_clicked,
        #                                 parent=self)
        # preset_layout.addWidget(select_and_apply_preset_btn)
        # preset_layout.addWidget(export_preset_btn)
        # # ------------------------------------------------------------
        #
        # # Structure Layout ------------------------------------------
        # structure_layout = QHBoxLayout()
        # print_asset_structure_btn = SmartButton(
        #         icon=self.print_icn,
        #         signal=self.print_asset_structure_clicked, parent=self)
        #
        # update_pymel_limbs_btn = SmartButton(
        #         icon=update_pymel_limbs_icon,
        #         signal=self.update_limb_models_clicked, parent=self)
        #
        # change_limb_type_btn = SmartButton(
        #         icon=change_limb_type_icon,
        #         signal=self.change_limb_type_clicked, parent=self)
        #
        # structure_layout.addWidget(print_asset_structure_btn)
        # structure_layout.addWidget(update_pymel_limbs_btn)
        # structure_layout.addWidget(change_limb_type_btn)
        # # ------------------------------------------------------------
        #
        # grid_layout = add_grid_layout([('Preset', preset_layout),
        #                                ('Structure', structure_layout)])

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [
            ('change_type', self.change_limb_type_clicked,
             'Change selected Limb Type'),

            (SmartIcon('parent', color='yellow'), self.parent_limbs_clicked,
             'Parent selected limbs'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
