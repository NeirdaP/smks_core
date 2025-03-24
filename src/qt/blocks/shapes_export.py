"""Shapes Export."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ShapesExport(QWidget):
    """Shapes Export."""

    ui_name = 'ShapesExport'

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.model = model

        layout = QVBoxLayout()
        h_layout = QHBoxLayout()

        settings = (
            (self.export_shape_data, 'shape_export'),
            (self.import_shape_data, 'shape_import')
        )
        for callback, icon in settings:
            button = SmartButton(callback=callback, icon=SmartIcon(icon))
            h_layout.addWidget(button)
        layout.addLayout(h_layout)
        layout.addStretch()
        self.setLayout(layout)
