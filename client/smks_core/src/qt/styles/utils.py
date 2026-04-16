from __future__ import annotations

"""Css StyleSheets related functions"""
# Standard Libraries
import html

# Qtpy
from qtpy.QtGui import QColor

# Core - Utils
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.colors import PrefColor
from smks_core.src.smks_utils.python import check_type

# Core - Qt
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
                      text_color=None, align: AlignType = None):
    return get_style(q_class=q_class, bg_color=bg_color, font=font,
                     text_color=text_color, align=align)


def get_selector(widget_type: str,
                 pseudo_class: CssPseudoClass | None = None):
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


def get_background_color_declaration_block(color: Color | None):
    return _get_declaration_block(CssProperty.BACKGROUND_COLOR,
                                  [color, ])


def get_text_color_declaration_block(color: Color):
    return _get_declaration_block(CssProperty.COLOR, [color, ])


def get_corner_declaration_block(value: int | CssCorner):
    return _get_declaration_block(CssProperty.BORDER_RADIUS, [value, ])


def get_padding_declaration_block(value: int):
    return _get_declaration_block(CssProperty.PADDING, [value, ])


def get_outline_declaration_block(values: tuple | list):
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


def get_rule_set(selector, declaration_blocks: list):
    declaration_blocks_str = ''.join(declaration_blocks)
    return f"""{selector} {{ {declaration_blocks_str} }}"""


def get_style_sheet_from_rule_sets(rule_sets: list):
    return ''.join(rule_sets)


def get_styled_rich_text(text: str, *, color=None, italic=True, bold=False):
    safe = html.escape(text)
    styles = []
    if color: styles.append(f"color: {color}")
    if italic: styles.append("font-style: italic")
    if bold: styles.append("font-weight: bold")
    style_str = "; ".join(styles)
    return f"<span style='{style_str}'>{safe}</span>"


def get_italic_rich_text(text: str) -> str:
    """Returns given str as a grayed-out html rich-text."""
    # return f"<span style='font-style: italic;'>{text}</span>"
    return get_styled_rich_text(text, italic=True)
# endregion


# region Private Functions
def _get_declaration_block(css_property: CssProperty, values: list):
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
