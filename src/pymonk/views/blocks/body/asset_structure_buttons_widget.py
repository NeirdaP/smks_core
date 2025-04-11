from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AssetStructureButtonsWidget(QWidget):
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()
    build_or_rebuild_asset_guides_clicked = Signal()
    mirror_asset_guides_clicked = Signal()
    delete_asset_guides_clicked = Signal()
    build_or_rebuild_asset_mod_clicked = Signal()
    delete_asset_mod_clicked = Signal()
    build_or_rebuild_asset_rig_clicked = Signal()
    delete_asset_rig_clicked = Signal()
    update_limb_models_clicked = Signal()
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()


    def __init__(self, parent=None):
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [
            ('preset', self.select_and_apply_preset_clicked,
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
             'Delete rig for every limb in the asset'),

            (SmartIcon('update2', color='yellow'),
             self.update_limb_models_clicked,
             'Update every outdated limb model'),

            (SmartIcon('save', color='yellow'),
             self.export_preset_clicked,
             'Export structure preset from asset'),

            ('print', self.print_asset_structure_clicked,
             'Print asset structure'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
