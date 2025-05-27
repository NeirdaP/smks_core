from qtpy.QtWidgets import QHBoxLayout, QLabel

from smks_core.src.pymonk.views.blocks.footers.abstract_footer_widget import (
    AbstractFooterWidget)
from smks_core.src.pymonk.views.widgets.lod_slider import LodSlider
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AnimToolsFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        visibility_icon = SmartIcon('display')

        main_layout = QHBoxLayout()

        self.lod_slider = LodSlider()

        label = QLabel('Lod', parent=self)
        # pixmap = visibility_icon.pixmap(24, 24)
        # label.setPixmap(pixmap)

        main_layout.addWidget(label)
        main_layout.addWidget(self.lod_slider)
        main_layout.addStretch(1)
        # main_layout.addWidget(self.hierarchy_check_box)
        # main_layout.addStretch(1)

        self.setLayout(main_layout)
