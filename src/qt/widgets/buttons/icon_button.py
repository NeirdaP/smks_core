from qtpy.QtCore import Qt
from qtpy.QtWidgets import QPushButton

from smks_core.src.maya.ui.messages import display_hud_message


class IconWidget(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def mousePressEvent(self, event):
        display_hud_message(str(self.toolTip()), time=1.0)

    def enterEvent(self, event):
        self.setAttribute(Qt.WA_UnderMouse, False)
