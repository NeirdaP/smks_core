from qtpy.QtWidgets import QLabel

from smks_core.src.pymonk.views.blocks.footers.abstract_footer_widget import \
    AbstractFooterWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class AnimToolsFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        visibility_icon = SmartIcon('display')

        label = QLabel()
        pixmap = visibility_icon.pixmap(24, 24)
        label.setPixmap(pixmap)

        self.addWidget(label)
        self.addWidget(self.lod_slider)
        self.addStretch(1)
        self.addWidget(self.hierarchy_check_box)
        self.addStretch(1)
        for widget in (self._fit_view_btn, self._refresh_btn):
            self.addWidget(widget)
