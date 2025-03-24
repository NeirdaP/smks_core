from typing import Union, Callable

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER
from smks_core.src.qt.styles.enums import (CssColor, CssWidth,
                                           CssBorderStyle, CssCorner)
from smks_core.src.qt.widgets.buttons.expanding_button import (
    ExpandingButton)


class CheckButton(ExpandingButton):

    # General
    _PADDING = 5
    _BACKGROUND_COLOR = CssColor.BACKGROUND
    _OUTLINE_WIDTH = CssWidth.OUTLINE
    _OUTLINE_STYLE = CssBorderStyle.SOLID
    _OUTLINE_COLOR = CssColor.OUTLINE
    _RADIUS: int = CssCorner.RADIUS

    # Hover
    _HOVER_BACKGROUND_COLOR = CssColor.BACKGROUND_HOVERED

    # Checked
    _CHECKED_BACKGROUND_COLOR = CssColor.BACKGROUND_CHECKED
    _CHECKED_OUTLINE_WIDTH = CssWidth.OUTLINE_CHECKED
    _CHECKED_OUTLINE_STYLE = CssBorderStyle.SOLID
    _CHECKED_OUTLINE_COLOR = CssColor.OUTLINE_CHECKED

    # Marked
    _MARKED_BACKGROUND_COLOR = CssColor.BACKGROUND_MARKED
    _MARKED_OUTLINE_WIDTH: int = CssWidth.OUTLINE_MARKED
    _MARKED_OUTLINE_STYLE: str = CssBorderStyle.SOLID
    _MARKED_OUTLINE_COLOR = CssColor.OUTLINE_MARKED
    _MARKED_TEXT_COLOR = CssColor.TEXT_MARKED

    def __init__(self, icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal = None,
                 callback: Callable = None,
                 parent: QWidget = None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)
        self.setCheckable(True)

        if signal:
            self.toggled.connect(signal.emit)

        if callback:
            self.toggled.connect(callback)

        self.set_clickable(True)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.toggled

    def set_marked(self, marked: bool):
        LOGGER.info(f'Settings {self} as marked.')
        self.setChecked(False)
        super().set_marked(marked)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            if self._marked:
                LOGGER.info(f'Unmarking {self}')
                self.set_marked(False)
            # self.set_marked(False)
            # self.update_style()
            super().mousePressEvent(event)
        else:
            event.ignore()
