from pathlib import Path
from typing import Union

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLineEdit, QLabel)

from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.pymonk.views.blocks.buttons_widget import ButtonsWidget
from smks_core.src.pymonk.views.blocks.footers.abstract_footer_widget import (
    AbstractFooterWidget)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class PymonkFooterWidget(AbstractFooterWidget):
    limbs_mode_clicked = Signal()
    guides_mode_clicked = Signal()
    anim_mode_clicked = Signal()

    # ButtonsWidget
    print_asset_clicked = Signal()
    export_asset_structure_clicked = Signal()
    import_asset_structure_clicked = Signal()
    export_guides_matrix_clicked = Signal()
    import_guides_matrix_clicked = Signal()
    export_guide_joints_shape_clicked = Signal()
    import_guide_joints_shape_clicked = Signal()
    export_anims_shape_clicked = Signal()
    import_anims_shape_clicked = Signal()
    mass_export_skin_clicked = Signal()
    mass_import_skin_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(footer_layout)

        buttons_layout = QVBoxLayout()

        mode_buttons_layout = QVBoxLayout()
        mode_buttons_layout.setContentsMargins(0, 0, 0, 0)

        limbs_icn = SmartIcon('limbs')
        guides_icn = SmartIcon('guides')
        anim_icn = SmartIcon('anim')

        self._path_line_edit = QLineEdit()
        self._path_line_edit.setReadOnly(True)

        self._limbs_mode_btn = QPushButton(text='Limbs', parent=self)
        self._limbs_mode_btn.clicked.connect(self.limbs_mode_clicked)
        self._limbs_mode_btn.setToolTip('Set Limb Mode')

        self._guides_mode_btn = QPushButton(text='Guides', parent=self)
        self._guides_mode_btn.clicked.connect(self.guides_mode_clicked)
        self._guides_mode_btn.setToolTip('Set Guides Mode')

        self._anim_mode_btn = QPushButton(text='Anim', parent=self)
        self._anim_mode_btn.clicked.connect(self.anim_mode_clicked)
        self._anim_mode_btn.setToolTip('Set Animation Mode')

        mode_buttons_layout.addWidget(self._limbs_mode_btn)
        mode_buttons_layout.addWidget(self._guides_mode_btn)
        mode_buttons_layout.addWidget(self._anim_mode_btn)

        # buttons ------------------------------
        buttons_sub_layout = QHBoxLayout()
        buttons_sub_layout.setContentsMargins(0, 0, 0, 0)

        cb_layout = QVBoxLayout()
        cb_layout.addWidget(self._constrain_msh_grp_check_box)
        cb_layout.addWidget(self._auto_backup_skin_weights_check_box)

        widgets = (self._mirror_direction_radio_button_layout,
                   None,
                   cb_layout,
                   self._set_background_btn,
                   self._select_additional_anims_btn,
                   self._fit_view_btn,
                   self._refresh_btn,
                   self._show_log_btn)
        for widget in widgets:
            if widget is None:
                buttons_sub_layout.addStretch(1)
            else:
                if isinstance(widget, QWidget):
                    buttons_sub_layout.addWidget(widget)
                else:
                    buttons_sub_layout.addLayout(widget)
        # -------------------------------------
        self.buttons_widget = ButtonsWidget()
        connect_child_signals_to_parent_signals(self.buttons_widget, self)

        buttons_layout.addWidget(QLabel('Asset data directory:'))
        buttons_layout.addWidget(self._path_line_edit)
        buttons_layout.addWidget(self.buttons_widget)

        stack_layout = QVBoxLayout()
        stack_layout.addLayout(buttons_sub_layout)
        stack_layout.addLayout(buttons_layout)

        footer_layout.addLayout(mode_buttons_layout)
        footer_layout.addLayout(stack_layout)
        # self.layout().addWidget(self.mass_skin_import_widget)

    def set_directory_path(self, path: Union[str, Path]):
        self._path_line_edit.setText(str(path))

    def set_constrain_msh_grp_state(self, state: bool):
        self._constrain_msh_grp_check_box.setChecked(state)
    def set_auto_backup_skin_weights_state(self, state: bool):
        self._auto_backup_skin_weights_check_box.setChecked(state)
