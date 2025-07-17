from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout, QLabel

from smks_core.src.pymonk.views.blocks.footers.abstract_footer_widget import (
    AbstractFooterWidget)
from smks_core.src.pymonk.views.widgets.lod_slider import LodSlider
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AnimToolsFooterWidget(AbstractFooterWidget):
    lod_value_changed = Signal(int)

    def __init__(self):
        super().__init__()

        visibility_icon = SmartIcon('display')

        main_layout = QHBoxLayout()

        lod_slider = LodSlider()
        lod_slider.valueChanged.connect(self.lod_value_changed.emit)

        label = QLabel('Lod', parent=self)
        # pixmap = visibility_icon.pixmap(24, 24)
        # label.setPixmap(pixmap)

        main_layout.addWidget(label)
        main_layout.addWidget(lod_slider)
        main_layout.addStretch(1)
        # main_layout.addWidget(self.hierarchy_check_box)
        # main_layout.addStretch(1)

        self.setLayout(main_layout)
