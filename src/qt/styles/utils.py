"""Css StyleSheets related functions"""
from typing import Tuple, Union, Optional, List

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor

from smks_core.src.python.object_types import check_type
from smks_core.src.qt.colors.constants import LIGHT_SHIFT
from smks_core.src.qt.styles.enums import (AlignType, CssProperty,
                                           CssPseudoClass)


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


def get_css_value(value) -> str:
    if value is None:
        return ''
    if isinstance(value, int):
        value = f'{value}px'
    return value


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


def get_declaration_block(css_property: CssProperty, values: List):
    """

    Args:
        css_property:
        *values:

    Returns:
        Css StyleSheet declaration block (e.g., background-color: #f4d03f;).
    """
    check_type(css_property, CssProperty, 'css_property')
    check_type(values, (tuple, list), 'values')
    valid_values = [get_css_value(_) for _ in values if _]
    if valid_values:
        values_str = ' '.join(valid_values)
        return f'{css_property.value}: {values_str};'
    return ''


def get_background_color_declaration_block(value):
    return get_declaration_block(CssProperty.BACKGROUND_COLOR, [value, ])


def get_text_color_declaration_block(value):
    return get_declaration_block(CssProperty.COLOR, [value, ])


def get_corner_declaration_block(value):
    return get_declaration_block(CssProperty.BORDER_RADIUS, [value, ])


def get_padding_declaration_block(value):
    return get_declaration_block(CssProperty.PADDING, [value, ])


def get_outline_declaration_block(values: Union[Tuple, List]):
    return get_declaration_block(CssProperty.BORDER, values)


def get_lighter_color(color: Union[QColor, str, int]) -> str:
    return QColor(color).lighter(LIGHT_SHIFT).name()


def get_darker_color(color: Union[QColor, str, int]) -> str:
    return QColor(color).darker(LIGHT_SHIFT).name()


def get_grey_shade_from_color(color):
    lightness = QColor(color).lightness()
    return QColor(lightness, lightness, lightness)


def get_hover_color(color: QColor) -> str:
    return get_lighter_color(color)


def get_pressed_color(color: QColor):
    return get_darker_color(color)


def get_disabled_bg_color(color: QColor):
    return get_grey_shade_from_color(color)


def get_disabled_tx_color(color: QColor):
    return QColor(Qt.darkGray)

def get_rule_set(selector, declaration_blocks: List):
    declaration_blocks_str = ''.join(declaration_blocks)
    return f"""{selector} {{ {declaration_blocks_str} }}"""

def get_style_sheet_from_rule_sets(rule_sets: List):
    return ''.join(rule_sets)
