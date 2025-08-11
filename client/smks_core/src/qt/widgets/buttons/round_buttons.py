from typing import Union, Callable

from qtpy.QtWidgets import QWidget
from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon

from smks_core.src.colors.data_formats import Color
from smks_core.src.colors.enums import PrefColor
from smks_core.src.qt.styles.enums import (CssColorStyle, CssBorderStyle,
                                           CssWidth, CssCorner)
from smks_core.src.qt.styles.utils import (get_disabled_bg_color,
                                           get_disabled_tx_color,
                                           get_hover_color)
# from smks_core.src.qt.styles import (CssCorner, CssColorStyle, CssWidth,
#                                      CssBorderStyle)
# from smks_core.src.qt.styles import (get_hover_color,
#                                      get_disabled_bg_color,
#                                      get_disabled_tx_color)

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class RoundButton(SmartButton):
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

    @property
    def _padding(self):
        return 5

    @property
    def _background_color(self) -> Color:
        return CssColorStyle.BACKGROUND

    @property
    def _checked_background_color(self) -> Color:
        return CssColorStyle.BACKGROUND_CHECKED

    @property
    def _checked_outline_color(self) -> Color:
        return CssColorStyle.OUTLINE_CHECKED

    @property
    def _checked_outline_style(self) -> CssBorderStyle:
        return CssBorderStyle.SOLID

    @property
    def _checked_outline_width(self) -> CssWidth:
        return CssWidth.OUTLINE_CHECKED

    @property
    def _disabled_background_color(self) -> Color:
        return get_disabled_bg_color(self._BACKGROUND_COLOR)

    @property
    def _disabled_text_color(self) -> Color:
        return get_disabled_tx_color(self._text_color)
        # lightness = self._text_color.l_int
        # return Color(lightness, lightness, lightness)

    @property
    def _hover_background_color(self) -> Color:
        return get_hover_color(self._background_color)

    @property
    def _hover_text_color(self) -> Color:
        return get_hover_color(self._text_color)

    @property
    def _marked_background_color(self) -> Color:
        return CssColorStyle.BACKGROUND_MARKED

    @property
    def _marked_outline_color(self) -> Color:
        return CssColorStyle.OUTLINE_MARKED

    @property
    def _marked_outline_style(self) -> CssBorderStyle:
        return CssBorderStyle.SOLID

    @property
    def _marked_outline_width(self) -> int:
        return CssWidth.OUTLINE_MARKED

    @property
    def _marked_text_color(self) -> Color:
        return CssColorStyle.TEXT_MARKED

    @property
    def _outline_color(self):
        return CssColorStyle.OUTLINE

    @property
    def _outline_style(self) -> CssBorderStyle:
        return CssBorderStyle.SOLID

    @property
    def _outline_width(self):
        return CssWidth.OUTLINE

    @property
    def _radius(self):
        return CssCorner.RADIUS


class GreenButton(RoundButton):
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

    @property
    def _background_color(self) -> Color:
        return PrefColor.GREEN.value

    @property
    def _icon_color(self):
        return self._background_color.contrast_text_color

    @property
    def _text_color(self):
        return self._background_color.contrast_text_color


class YellowButton(RoundButton):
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

    @property
    def _background_color(self):
        return PrefColor.YELLOW.value

    @property
    def _icon_color(self):
        return self._background_color.contrast_text_color

    @property
    def _text_color(self):
        return self._background_color.contrast_text_color


class RedButton(RoundButton):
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

    @property
    def _background_color(self):
        return PrefColor.RED.value

    @property
    def _icon_color(self):
        return self._background_color.contrast_text_color

    @property
    def _text_color(self):
        return self._background_color.contrast_text_color


class BlueButton(RoundButton):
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

    @property
    def _background_color(self):
        return PrefColor.LIGHT_BLUE.value

    @property
    def _icon_color(self):
        return self._background_color.contrast_text_color

    @property
    def _text_color(self):
        return self._background_color.contrast_text_color
