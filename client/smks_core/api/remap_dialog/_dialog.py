from typing import Dict, Optional

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QDialog, QLabel, QGridLayout, QVBoxLayout, QWidget,
                            QScrollArea, QHBoxLayout)

from smks_core.api.remap_dialog._data_structure import \
    get_optional_remaped_influence
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.api.remap_dialog._widgets import (MissingLineEdit,
                                                 RemapLineEdit)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class RemapInfluencesDialog(QDialog):
    """
    Dialog that lists every given missing influence, and allows user to define
    a remapped influence for it. This can be used to facilitate creation of
    skin cluster with old missing influences.
    """
    ui_name = 'Remap Influences Dialog'

    load_remap_dict_clicked = Signal()
    save_remap_dict_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.completer = None
        self._line_edits = []

        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        # self.setModal(True)

        # self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        self.message_label = QLabel(parent=self)

        name = 'RemapInfluencesDialog'
        self.setObjectName(name)
        self.setModal(True)

        main_layout = QVBoxLayout()

        load_save_layout = QHBoxLayout()

        load_btn = SmartButton(text='load', icon='load', parent=self)
        load_btn.clicked.connect(self.load_remap_dict_clicked)

        save_btn = SmartButton(text='save', icon='save', parent=self)
        save_btn.clicked.connect(self.save_remap_dict_clicked)

        load_save_layout.addWidget(load_btn)
        load_save_layout.addWidget(save_btn)

        # Scroll Area ---------------------------------------------------------
        scroll_area = QScrollArea(parent=self)
        scroll_area.setWidgetResizable(True)

        influences_widget = QWidget(parent=self)
        self.influences_layout = QGridLayout()
        # self.influences_layout.setColumnStretch(0, 0)
        # self.influences_layout.setColumnStretch(1, 1)
        influences_widget.setLayout(QVBoxLayout())
        influences_widget.layout().addLayout(self.influences_layout)
        influences_widget.layout().addStretch(1)

        scroll_area.setWidget(influences_widget)

        # Allow the scroll area to resize its content
        scroll_area.setWidgetResizable(True)

        scroll_area.setSizeAdjustPolicy(QScrollArea.AdjustToContents)

        # Buttons ------------------------------------------------------------
        buttons_layout = QGridLayout()
        self.accept_button = SmartButton(text='Ok', parent=self)
        self.reject_button = SmartButton(text='Cancel', parent=self)

        self.accept_button.clicked.connect(self.accept)
        self.reject_button.clicked.connect(self.reject)

        buttons_layout.addWidget(self.accept_button, 0, 0)
        buttons_layout.addWidget(self.reject_button, 0, 1)

        main_layout.addWidget(self.message_label)
        main_layout.addLayout(load_save_layout)
        main_layout.addWidget(scroll_area)
        main_layout.addLayout(buttons_layout)

        self.setLayout(main_layout)

    # region Properties
    @property
    def line_edits(self):
        return self._line_edits
    # endregion

    # region Public Methods
    def update_missing_influences_widget(
            self, missing_influences, scene_joints,
            remap_dict: Optional[Dict]=None):
        LOGGER.info('Updating missing_influences_widget...')
        LOGGER.info(f'missing_influences: {missing_influences}')
        LOGGER.info(f'scene_joints: {scene_joints}')
        LOGGER.info(f'remap_dict: {remap_dict}')
        self.message_label.setText(f'{len(missing_influences)} missing '
                                   f'influences need remapping.')
        self._clear_remap_widgets()
        for row, influence in enumerate(missing_influences):
            remapped_influence = get_optional_remaped_influence(remap_dict,
                                                                influence)
            self._add_remap_widgets(influence, scene_joints, row,
                                    remapped_influence=remapped_influence)

    def get_remap_dict(self) -> dict:
        """
        Returns:
            remapped influences dict.
        """
        remap_dict = {}
        for line_edit in self.line_edits:
            item_dict = line_edit.get_mapping_dict()
            remap_dict.update(item_dict)
        LOGGER.info('remap_dict:')
        for key, value in remap_dict.items():
            LOGGER.info(f'{get_(1)}- {key}: {value}')
        return remap_dict
    # endregion

    # region Private Methods
    def _clear_influences_layout(self):
        for widget in self.influences_layout.children():
            widget.deleteLater()

    def _clear_remap_widgets(self):
        self._clear_influences_layout()
        self._line_edits.clear()

    def _add_remap_widgets(self, missing_influence, scene_joints, row: int,
                           remapped_influence: str=None):
        """

        Args:
            missing_influence: Missing influence name
            scene_joints:
            row:
            remapped_influence: Optional influence, if loading a remap_dict.

        Returns:

        """
        layout = self.influences_layout
        missing_influence_line_edit = MissingLineEdit(missing_influence,
                                                      parent=self)
        missing_influence_line_edit.setReadOnly(True)
        line_edit = RemapLineEdit(missing_influence, scene_joints,
                                  remapped_influence=remapped_influence,
                                  parent=self)
        self._line_edits.append(line_edit)
        layout.addWidget(missing_influence_line_edit, row, 0)
        layout.addWidget(line_edit, row, 1)
    # endregion
