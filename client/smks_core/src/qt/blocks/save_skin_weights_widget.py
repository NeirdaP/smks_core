from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QWidget

from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.mass_skin_export_widget import (
    MassSkinExportWidget)

from smks_core.src.qt.blocks.skin_export_widget import SkinExportWidget
from smks_core.src.qt.signals import ItemChange


class SaveSkinWeightsWidget(QWidget):
    """
    Save/Load Skin Weights to/from external file.
    """
    icon_name = 'save_yellow'

    # SkinExportWidget
    deformable_item_changed = Signal(ItemChange)
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)
    import_skin_from_path_clicked = Signal()
    export_skin_to_path_clicked = Signal()

    # MassSkinExportWidget
    import_skin_weights_on_selected_clicked = Signal()
    export_skin_weights_from_selected_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.skin_export_widget = SkinExportWidget(parent=self)
        # self._skin_export_widget_controller = self.skin_export_widget.controller()
        self.mass_skin_export_widget = MassSkinExportWidget(parent=self)

        main_layout = QVBoxLayout()

        main_layout.addWidget(self.skin_export_widget)
        main_layout.addWidget(self.mass_skin_export_widget)
        main_layout.addStretch()

        self.setLayout(main_layout)

        # connect signals
        connect_children_signals_to_parent([
            self.skin_export_widget, self.mass_skin_export_widget], self)
