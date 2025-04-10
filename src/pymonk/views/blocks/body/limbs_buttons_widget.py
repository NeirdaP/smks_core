from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from smks_core.src.qt.blocks.layouts.utils import add_grid_layout
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LimbsButtonsWidget(QWidget):

    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    select_and_apply_preset_clicked = Signal()
    change_limb_type_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        update_pymel_limbs_icon = SmartIcon('update2', color='yellow')
        change_limb_type_icon = SmartIcon('change_type')

        # Preset Layout ------------------------------------------------------
        preset_layout = QHBoxLayout()
        select_and_apply_preset_btn = SmartButton(
                icon=self.preset_icon,
                signal=self.select_and_apply_preset_clicked, parent=self)

        export_preset_btn = SmartButton(icon=self.export_icn,
                                        signal=self.export_preset_clicked,
                                        parent=self)
        preset_layout.addWidget(select_and_apply_preset_btn)
        preset_layout.addWidget(export_preset_btn)
        # ------------------------------------------------------------

        # Structure Layout ------------------------------------------
        structure_layout = QHBoxLayout()
        print_asset_structure_btn = SmartButton(
                icon=self.print_icn,
                signal=self.print_asset_structure_clicked, parent=self)

        update_pymel_limbs_btn = SmartButton(
                icon=update_pymel_limbs_icon,
                signal=self.update_limb_models_clicked, parent=self)

        change_limb_type_btn = SmartButton(
                icon=change_limb_type_icon,
                signal=self.change_limb_type_clicked, parent=self)

        structure_layout.addWidget(print_asset_structure_btn)
        structure_layout.addWidget(update_pymel_limbs_btn)
        structure_layout.addWidget(change_limb_type_btn)
        # ------------------------------------------------------------

        grid_layout = add_grid_layout([('Preset', preset_layout),
                                       ('Structure', structure_layout)])

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [('preset', self.select_and_apply_preset_clicked,
                    'Select and apply preset to asset'),

            ('add', self.add_child_limb_on_selected_clicked,
             'Add a child limb to the currently selected limb(s)'),

            ('mirror_asset_limbs', self.mirror_asset_limbs_clicked,
             'Mirror every sided limb in the asset that has the "auto_mirror" '
             'enabled'),

            ('delete', self.delete_asset_limbs_clicked,
             'Delete all asset limbs except for the root'),

            ('asset_guides', self.build_or_rebuild_asset_guides_clicked,
             'Build or Rebuild guides for every limb in the asset'),

            ('mirror_asset_guides', self.mirror_asset_guides_clicked,
             'Mirror guides settings (placement and shapes) for every limb in '
             'the asset'),

            ('delete', self.delete_asset_guides_clicked,
             'Delete guides for every limb in the asset'),

            ('eye', self.build_or_rebuild_asset_mod_clicked,
             'Build or Rebuild geometry for every limb in the asset'),

            ('delete', self.delete_asset_mod_clicked,
             'Delete geometry for every limb in the asset'),

            ('asset_guides', self.build_or_rebuild_asset_rig_clicked,
             'Build or Rebuild rig for every limb in the asset'),

            ('delete', self.delete_asset_rig_clicked,
             'Delete rig for every limb in the asset'), ]
        btns = []
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)
            btns.append(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
