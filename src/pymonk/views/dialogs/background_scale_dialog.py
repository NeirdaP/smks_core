from qtpy.QtWidgets import QDialog, QVBoxLayout, QLabel, QDoubleSpinBox


class BackgroundScaleDialog(QDialog):

    def __init__(self, asset, pixmap_item, parent=None):
        super().__init__(parent)
        self.setLayout(QVBoxLayout())
        self._asset = asset
        self._pixmap_item = pixmap_item

        spin_box = QDoubleSpinBox()
        spin_box.setMinimum(0.1)
        spin_box.setSingleStep(0.1)
        spin_box.valueChanged.connect(self.set_background_scale)
        spin_box.setValue(asset.background_scale)

        self.layout().addWidget(QLabel('Scale'))
        self.layout().addWidget(spin_box)

    @property
    def asset(self):
        return self._asset

    @property
    def pixmap_item(self):
        return self._pixmap_item

    def set_background_scale(self, scale_value):
        self.asset.background_scale = scale_value
        self.pixmap_item.setScale(scale_value)
