from typing import Union, Callable, Optional

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.styles.enums import (CssColorStyle, CssWidth,
                                           CssBorderStyle, CssCorner)
from smks_core.src.qt.widgets.buttons.expanding_button import (
    ExpandingButton)


class CheckButton(ExpandingButton):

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
        self.update_style()

    @property
    def _background_color(self):
        return CssColorStyle.BACKGROUND

    @property
    def _checked_background_color(self) -> Optional[Color]:
        return CssColorStyle.BACKGROUND_CHECKED

    @property
    def _checked_outline_color(self) -> Optional[Color]:
        return CssColorStyle.OUTLINE_CHECKED

    @property
    def _checked_outline_style(self) -> Optional[CssBorderStyle]:
        return CssBorderStyle.SOLID

    @property
    def _checked_outline_width(self) -> Optional[CssWidth]:
        return CssWidth.OUTLINE_CHECKED

    @property
    def _hover_background_color(self) -> Optional[Color]:
        return CssColorStyle.BACKGROUND_HOVERED

    @property
    def _marked_background_color(self) -> Optional[Color]:
        return CssColorStyle.BACKGROUND_MARKED

    @property
    def _marked_outline_color(self) -> Optional[Color]:
        return CssColorStyle.OUTLINE_MARKED

    @property
    def _marked_outline_style(self) -> Optional[CssBorderStyle]:
        return CssBorderStyle.SOLID

    @property
    def _marked_outline_width(self) -> Optional[int]:
        return CssWidth.OUTLINE_MARKED

    @property
    def _marked_text_color(self) -> Optional[Color]:
        return CssColorStyle.TEXT_MARKED

    @property
    def _outline_color(self) -> Optional[Color]:
        return CssColorStyle.OUTLINE

    @property
    def _padding(self):
        return 5

    @property
    def _radius(self) -> Optional[CssCorner]:
        return CssCorner.RADIUS

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.toggled

    @property
    def _outline_style(self) -> CssBorderStyle:
        return CssBorderStyle.SOLID

    @property
    def _outline_width(self):
        return CssWidth.OUTLINE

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
