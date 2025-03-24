from qtpy.QtWidgets import QVBoxLayout, QWidget

from smks_core.src.qt.blocks.mass_skin_export_widget import (
    MassSkinExportWidget)
from smks_core.src.qt.blocks.skin_export_widget import SkinExportWidget


class SaveSkinWeightsWidget(QWidget):
    """
    Save/Load Skin Weights to/from external file.
    """

    icon_name = 'save_yellow'

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None

        self.skin_export_widget = SkinExportWidget()
        self.mass_skin_export_widget = MassSkinExportWidget()

        self.setLayout(QVBoxLayout())
        self.layout().addWidget(self.skin_export_widget)
        self.layout().addWidget(self.mass_skin_export_widget)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def increment(self):
        return self.mass_skin_export_widget.increment

    @property
    def file_path(self):
        return self.skin_export_widget.file_path

    def set_controller(self, controller):
        if self.controller:
            raise RuntimeError(f'A controller has already been set: '
                               f'{self.controller}')
        self._controller = controller

        self.skin_export_widget.set_controller(controller)
        self.mass_skin_export_widget.set_controller(controller)

    def get_file_path_widget(self):
        return self.skin_export_widget.get_file_path_widget()
