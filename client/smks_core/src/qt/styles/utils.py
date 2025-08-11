"""Css StyleSheets related functions"""
from typing import Tuple, Union, Optional, List

from qtpy.QtGui import QColor

from smks_core.src.colors.data_formats import Color
from smks_core.src.colors.enums import PrefColor
from smks_core.src.python.object_types import check_type
from smks_core.src.qt.colors.constants import LIGHT_SHIFT
from smks_core.src.qt.styles.enums import (AlignType, CssPseudoClass,
                                           CssProperty, CssCorner)


# region Public Methods
def get_style(q_class: str='QWidget',
              bg_color: QColor=None,
              text_color: QColor=None,
              font=None,
              align: AlignType=None) -> str:
    """
    examples:
    QWidget {font: bold; color: dark grey; background_color: yellow}
    QLabel {qproperty-alignment: AlignRight; color: green}
    Args:
        q_class:
        bg_color:
        font:
        text_color:
        align:

    Returns:

    """
    style_string = ''
    if font:
        style_string += f'font: {font};'
    if text_color:
        style_string += f'color: {text_color.name()};'
    if align:
        style_string += f'qproperty-alignment: {align.value};'
    if bg_color:
        style_string += f'background-color: {bg_color.name()};'
    # Compute style string
    return f'{q_class} {{{style_string}}}'


def get_colored_style(q_class='QWidget', bg_color=None, font=None,
                      text_color=None, align: AlignType =None):
    return get_style(q_class=q_class, bg_color=bg_color, font=font,
                     text_color=text_color, align=align)


def get_selector(widget_type: str,
                 pseudo_class: Optional[CssPseudoClass]=None):
    if pseudo_class is None:
        pseudo_class = ''
    return f'{widget_type}{pseudo_class}'

def get_hover_selector(widget_type):
    return get_selector(widget_type, CssPseudoClass.HOVER)

def get_pressed_selector(widget_type):
    return get_selector(widget_type, CssPseudoClass.PRESSED)

def get_checked_selector(widget_type):
    return get_selector(widget_type, CssPseudoClass.CHECKED)

def get_disabled_selector(widget_type):
    return get_selector(widget_type, CssPseudoClass.DISABLED)

def get_focus_selector(widget_type):
    return get_selector(widget_type, CssPseudoClass.FOCUS)


def get_background_color_declaration_block(color: Optional[Color]):
    return _get_declaration_block(CssProperty.BACKGROUND_COLOR,
                                  [color, ])


def get_text_color_declaration_block(color: Color):
    return _get_declaration_block(CssProperty.COLOR, [color, ])


def get_corner_declaration_block(value: Union[int, CssCorner]):
    return _get_declaration_block(CssProperty.BORDER_RADIUS, [value, ])


def get_padding_declaration_block(value: int):
    return _get_declaration_block(CssProperty.PADDING, [value, ])


def get_outline_declaration_block(values: Union[Tuple, List]):
    return _get_declaration_block(CssProperty.BORDER, values)


def get_hover_color(color: Color) -> Color:
    return _get_lighter_color(color)


def get_disabled_bg_color(color: Color) -> Color:
    # return get_grey_shade_from_color(color)
    lightness = color.l
    return Color(lightness, lightness, lightness)


def get_disabled_tx_color(color: Color) -> Color:
    # return QColor(Qt.darkGray)
    return PrefColor.DARK_GREY.value

def get_rule_set(selector, declaration_blocks: List):
    declaration_blocks_str = ''.join(declaration_blocks)
    return f"""{selector} {{ {declaration_blocks_str} }}"""


def get_style_sheet_from_rule_sets(rule_sets: List):
    return ''.join(rule_sets)
# endregion


# region Private Functions
def _get_declaration_block(css_property: CssProperty, values: List):
    """

    Args:
        css_property:
        *values:

    Returns:
        Css StyleSheet declaration block (e.g., background-color: #f4d03f;).
    """
    check_type(css_property, CssProperty, 'css_property')
    valid_values = [_get_css_value(_) for _ in values if _]
    if valid_values:
        values_str = ' '.join(valid_values)
        return f'{css_property.value}: {values_str};'
    return ''


def _get_lighter_color(color: Color, shift=LIGHT_SHIFT) -> Color:
    return color.lighter(shift)


def _get_css_value(value) -> str:
    if value is None:
        return ''
    if isinstance(value, int):
        value = f'{value}px'
    elif isinstance(value, Color):
        value = value.css_rgba
    return value
# endregion
