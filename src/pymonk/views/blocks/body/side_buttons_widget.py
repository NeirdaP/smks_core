from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.blocks.body.asset_structure_buttons_widget\
    import AssetStructureButtonsWidget
from smks_core.src.pymonk.views.blocks.body.guides_buttons_widget import (
    GuidesButtonsWidget)
from smks_core.src.pymonk.views.blocks.body.limbs_buttons_widget import (
    LimbsButtonsWidget)
from smks_core.src.pymonk.views.blocks.body.permanent_buttons_widget import \
    PermanentButtonsWidget
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)


class SideButtonsWidget(QWidget):
    """
    Widget responsible for displaying various sets of buttons:
    - Asset Structure related buttons (Apply preset, etc...)
    - Limbs related buttons (re-parent limb, etc...)
    - Guides related buttons (lock_guides, unlock_guides, etc...)
    """
    # AssetStructureButtonsWidget
    select_and_apply_preset_clicked = Signal()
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

    # LimbsButtonsWidget
    add_child_limb_on_selected_clicked = Signal()
    delete_selected_limbs_clicked = Signal()
    # select_and_apply_preset_clicked = Signal()  # double
    change_limb_type_clicked = Signal()
    parent_limbs_clicked = Signal()
    add_limb_geometries_on_selected_clicked = Signal()

    # GuidesButtonsWidget
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()
    print_guides_matrix_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        self._structure_buttons = AssetStructureButtonsWidget(parent=self)
        self._limbs_buttons = LimbsButtonsWidget(parent=self)
        self._guides_buttons = GuidesButtonsWidget(parent=self)

        self._widgets = [self._structure_buttons,
                         self._limbs_buttons,
                         self._guides_buttons]
        self._permanent_buttons = PermanentButtonsWidget(parent=self)

        for widget in self._widgets:
            main_layout.addWidget(widget)

        _widgets = self._widgets.copy()
        _widgets.append(self._permanent_buttons)
        connect_children_signals_to_parent(_widgets, self)

        main_layout.addStretch(1)
        main_layout.addWidget(self._permanent_buttons)

        self.setLayout(main_layout)

        self.show_asset_buttons()

    def show_asset_buttons(self):
        LOGGER.info('Showing asset buttons...')
        self._hide_widgets()
        self._structure_buttons.setVisible(True)

    def show_limbs_buttons(self):
        LOGGER.info('Showing limbs buttons...')
        self._hide_widgets()
        self._limbs_buttons.setVisible(True)

    def show_guides_buttons(self):
        LOGGER.info('Showing guides buttons...')
        self._hide_widgets()
        self._guides_buttons.setVisible(True)

    def _hide_widgets(self):
        for widget in self._widgets:
            widget.setVisible(False)
