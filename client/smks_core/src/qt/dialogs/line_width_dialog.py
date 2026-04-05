from qtpy.QtCore import Signal
from qtpy.QtWidgets import QDialog, QVBoxLayout, QDoubleSpinBox


class LineWidthDialog(QDialog):
    """Controller Resize."""
    line_width_changed = Signal(float)

    def __init__(self, parent=None):
        """."""
        super().__init__(parent=parent)
        self.setWindowTitle("Set shapes' line width value")
        self.setModal(False)

        main_layout = QVBoxLayout()

        spin_box = QDoubleSpinBox()
        spin_box.setMinimum(0.1)
        spin_box.setMaximum(3.0)
        spin_box.setSingleStep(0.1)
        spin_box.valueChanged.connect(self.line_width_changed)
        spin_box.setValue(1.0)

        main_layout.addWidget(spin_box)

        self.setLayout(main_layout)
