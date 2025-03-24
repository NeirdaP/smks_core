from typing import Union, Callable

from qtpy.QtCore import QSize, Signal
from qtpy.QtGui import QPainter, QIcon
from qtpy.QtWidgets import QSizePolicy, QStyleOptionButton, QStyle, QWidget

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ExpandingButton(SmartButton):
    """Same as Smart Button but with Expanding Icon feature."""

    def __init__(self,
                 icon: Union[QIcon, str]=None,
                 icon_color=None,
                 text: str=None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        """Constructor."""
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8  # minimum size of the icon

        expand_policy = QSizePolicy.Expanding
        size_policy = QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):
        """Redefine SubClassed event."""
        painter = QPainter()
        painter.begin(self)

        # ---- get default style ----
        opt = QStyleOptionButton()
        self.initStyleOption(opt)

        # ---- scale icon to button size ----
        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QSize(iconSize, iconSize)

        # ---- draw button ----
        self.style().drawControl(QStyle.CE_PushButton, opt, painter, self)

        painter.end()
