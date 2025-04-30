from typing import Union, Callable

from qtpy.QtWidgets import QWidget
from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QIcon

from smks_core.src.qt.colors.enums import NiceQColor
from smks_core.src.qt.styles.enums import (CssCorner, CssColor, CssWidth,
                                           CssBorderStyle)
from smks_core.src.qt.styles.utils import (get_hover_color,
                                           get_disabled_bg_color,
                                           get_disabled_tx_color,
                                           get_lighter_color)

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class RoundButton(SmartButton):
    # _PADDING = 5
    # _RADIUS: int = CssCorner.RADIUS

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

    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self._HOVER_TEXT_COLOR = get_hover_color(self._TEXT_COLOR)
        self._HOVER_BACKGROUND_COLOR = get_hover_color(self._BACKGROUND_COLOR)
        self._DISABLED_TEXT_COLOR = get_disabled_tx_color(self._TEXT_COLOR)
        self._DISABLED_BACKGROUND_COLOR = get_disabled_bg_color(
                self._BACKGROUND_COLOR)
        self.update_style()


class GreenButton(RoundButton):
    _BACKGROUND_COLOR = f'{NiceQColor.GREEN.name()}'
    _TEXT_COLOR = f'{get_lighter_color(Qt.green)}'
    _icon_color = f'{get_lighter_color(Qt.green)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self.update_style()


class YellowButton(RoundButton):
    _BACKGROUND_COLOR = f'{NiceQColor.YELLOW.name()}'
    _TEXT_COLOR = f'{get_lighter_color(Qt.yellow)}'
    _icon_color = f'{get_lighter_color(Qt.yellow)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self.update_style()


class RedButton(RoundButton):
    _BACKGROUND_COLOR = f'{NiceQColor.RED.name()}'
    _TEXT_COLOR = f'{get_lighter_color(Qt.red)}'
    _icon_color = f'{get_lighter_color(Qt.red)}'
    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, text=text, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self.update_style()
