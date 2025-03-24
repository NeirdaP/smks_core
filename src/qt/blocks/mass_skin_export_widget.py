from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QCheckBox)

from smks_core.src.pipe.file_paths import increment_file_path
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MassSkinExportWidget(QWidget):
    icon_name = 'export'

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None  # TODO - Remove

        # widgets
        self.ignore_missing_check_box = QCheckBox('Ignore Missing Influences')
        self.ignore_missing_check_box.setToolTip(
            'Automatically ignore missing influences when creating '
            'skinClusters. May result in inaccurate deformations after '
            'importing '
            'skin weights.')
        self.ignore_missing_check_box.setChecked(False)

        self.increment_check_box = QCheckBox('Incremental Export')
        self.increment_check_box.setToolTip(
            'Automatically increment version when exporting skin Data to avoid'
            ' data loss.')
        self.increment_check_box.setChecked(True)
        self.increment_check_box.setEnabled(False)

        self.mass_import_skin_button = SmartButton(icon=SmartIcon('import'))
        self.mass_export_skin_button = SmartButton(icon=SmartIcon('export'))

        # layouts
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)

        options_layout = QGridLayout()
        options_layout.setColumnStretch(0, 50)
        options_layout.setColumnStretch(1, 50)

        options_layout.addWidget(self.ignore_missing_check_box, 0, 0)
        options_layout.addWidget(self.increment_check_box, 0, 1)

        buttons_layout.addWidget(self.mass_import_skin_button)
        buttons_layout.addWidget(self.mass_export_skin_button)

        self.layout().addLayout(options_layout)
        self.layout().addLayout(buttons_layout)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def ignore_missing_influences(self):
        return self.ignore_missing_check_box.isChecked()

    @property
    def increment(self):
        return self.increment_check_box.isChecked()

    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def file_export_path(self):
        if self.increment:
            return increment_file_path(self.file_path, file_suffix=None)
        else:
            return self.file_path

    def set_controller(self, controller):
        """TODO - Implement Properly using signals"""
        self._controller = controller
        self.mass_import_skin_button.subscribe(
                controller.import_skin_weight_on_selected)
        self.mass_export_skin_button.subscribe(
                controller.export_skin_weights_from_selected)
