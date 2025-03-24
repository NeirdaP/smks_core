from PySide2.QtWidgets import QGroupBox, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.logging import LOGGER
from smks_core.src.maya.display import set_items_display_type
from smks_core.src.maya.nodes.xforms.cmds import get_all_transforms
from smks_core.src.maya.selection.pymel import get_selected_transforms
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.combo_boxes.display_type_combo_box import \
    DisplayTypeComboBox
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class DisplayTypeWidget(QGroupBox):
    def __init__(self, title='Display Type', *args, **kwargs):
        """Constructor."""
        super().__init__(title, *args, **kwargs)
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.display_type_combo_box = DisplayTypeComboBox()

        options_layout = QHBoxLayout()
        self.ignore_disabled_check_box = QCheckBox('Ignore Disabled')
        self.ignore_connected_check_box = QCheckBox('Ignore Connected')
        self.force_locked_check_box = QCheckBox('Force Locked')

        options_layout.addWidget(self.ignore_disabled_check_box)
        options_layout.addWidget(self.ignore_connected_check_box)
        options_layout.addWidget(self.force_locked_check_box)

        set_display_type_btn = SmartButton(self._set_display_type,
                                           icon=SmartIcon('display',
                                                          color='yellow'))

        self.layout().addWidget(self.display_type_combo_box)
        self.layout().addLayout(options_layout)
        self.layout().addWidget(set_display_type_btn)

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def display_type(self):
        return self.display_type_combo_box.get()

    @property
    def ignore_disabled(self):
        return self.ignore_disabled_check_box.isChecked()

    @property
    def ignore_connected(self):
        return self.ignore_connected_check_box.isChecked()

    @property
    def force_locked(self):
        return self.force_locked_check_box.isChecked()

    @property
    def all_transforms(self):
        return get_all_transforms()

    @show_error_dialog
    def _set_display_type(self):
        if self.selected_transforms:
            items = self.selected_transforms
        else:
            items = self.all_transforms
        LOGGER.info('self.display_type: {}'.format(self.display_type))
        LOGGER.info('self.ignore_disabled: {}'.format(self.ignore_disabled))
        LOGGER.info('self.force_locked: {}'.format(self.force_locked))
        LOGGER.info('self.ignore_connected: {}'.format(self.ignore_connected))
        set_items_display_type(items, value=self.display_type,
                               ignore_disabled=self.ignore_disabled,
                               force=self.force_locked,
                               ignore_connected=self.ignore_connected)
