from typing import Optional

from qtpy.QtWidgets import QWidget

from smks_core.src.colors.data_formats import Color
from smks_core.src.qt.styles.enums import CssBorderStyle, CssWidth, CssCorner
from smks_core.src.qt.styles.utils import (get_hover_selector, get_selector,
                                           get_pressed_selector,
                                           get_checked_selector,
                                           get_disabled_selector,
                                           get_focus_selector,
                                           get_background_color_declaration_block,
                                           get_outline_declaration_block,
                                           get_text_color_declaration_block,
                                           get_corner_declaration_block,
                                           get_padding_declaration_block,
                                           get_rule_set,
                                           get_style_sheet_from_rule_sets)


# from smks_core.src.qt.styles import CssBorderStyle, CssWidth, CssCorner
# from smks_core.src.qt.styles import (
#     get_background_color_declaration_block, get_outline_declaration_block,
#     get_text_color_declaration_block, get_corner_declaration_block,
#     get_padding_declaration_block, get_hover_selector, get_pressed_selector,
#     get_focus_selector, get_disabled_selector, get_checked_selector,
#     get_selector, get_style_sheet_from_rule_sets, get_rule_set)


class StyleMixin:
    """
    Mixin that should be added to QWidget subclasses to handle their stylesheet
    """
    def __init__(self: QWidget, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_style_sheet = self.styleSheet()  # store original sheet
        self._clickable = False  # Custom flag to track click-ability
        self._marked = False
        # self.update_style()

    # region Properties
    @property
    def _background_color(self) -> Optional[Color]:
        return None

    @property
    def _checked_background_color(self) -> Optional[Color]:
        return None

    @property
    def _checked_outline_color(self) -> Optional[Color]:
        return None

    @property
    def _checked_outline_style(self) -> Optional[CssBorderStyle]:
        return None

    @property
    def _checked_outline_width(self) -> Optional[CssWidth]:
        return None

    @property
    def _disabled_background_color(self) -> Optional[Color]:
        return None

    @property
    def _disabled_outline_color(self) -> Optional[CssBorderStyle]:
        return None

    @property
    def _disabled_outline_style(self) -> Optional[CssBorderStyle]:
        return None

    @property
    def _disabled_outline_width(self) -> Optional[CssWidth]:
        return None

    @property
    def _disabled_text_color(self) -> Optional[Color]:
        return None

    @property
    def _hover_background_color(self) -> Optional[Color]:
        return None

    @property
    def _hover_text_color(self) -> Optional[Color]:
        return None

    @property
    def _marked_background_color(self) -> Optional[Color]:
        return None

    @property
    def _marked_outline_color(self) -> Optional[Color]:
        return None

    @property
    def _marked_outline_style(self) -> Optional[CssBorderStyle]:
        return None

    @property
    def _marked_outline_width(self) -> Optional[int]:
        return None

    @property
    def _marked_text_color(self) -> Optional[Color]:
        return None

    @property
    def _outline_color(self) -> Optional[Color]:
        return None

    @property
    def _outline_style(self) -> Optional[CssBorderStyle]:
        return None

    @property
    def _outline_width(self) -> Optional[CssWidth]:
        return None

    @property
    def _padding(self) -> Optional[int]:
        return None


    @property
    def _radius(self) -> Optional[CssCorner]:
        return None

    @property
    def _text_color(self) -> Optional[Color]:
        return None

    @property
    def _widget_type(self) -> Optional[str]:
        raise NotImplementedError(f'Please define a _widget_type for: {self}')
    # endregion

    # region Public Methods
    def update_style(self: QWidget):
        """Update the stylesheet based on clickability and checked state."""
        self.setStyleSheet(self._get_style_sheet())

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable
        self.update_style()

    def set_marked(self, marked: bool):
        self._marked = marked
        self.update_style()
    # endregion

    # region Selectors
    def _get_selector(self):
        return get_selector(self._widget_type)

    def _get_hover_selector(self):
        return get_hover_selector(self._widget_type)

    def _get_pressed_selector(self):
        return get_pressed_selector(self._widget_type)

    def _get_checked_selector(self):
        return get_checked_selector(self._widget_type)

    def _get_disabled_selector(self):
        return get_disabled_selector(self._widget_type)

    def _get_focus_selector(self):
        return get_focus_selector(self._widget_type)
    # endregion

    # region Declaration Blocks
    def _get_background_color_declaration_block(self):
        return get_background_color_declaration_block(self._background_color)

    def _get_hover_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._hover_background_color)

    def _get_marked_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._marked_background_color)

    def _get_checked_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._checked_background_color)

    def _get_outline_declaration_block(self):
        return get_outline_declaration_block([self._outline_width,
                                              self._outline_style,
                                              self._outline_color])

    def _get_checked_outline_declaration_block(self):
        return get_outline_declaration_block([self._checked_outline_width,
                                              self._checked_outline_style,
                                              self._checked_outline_color])

    def _get_marked_outline_declaration_block(self):
        return get_outline_declaration_block([self._marked_outline_width,
                                              self._marked_outline_style,
                                              self._marked_outline_color])

    def _get_disabled_outline_declaration_block(self):
        return get_outline_declaration_block([self._disabled_outline_width,
                                             self._disabled_outline_style,
                                             self._disabled_outline_color])

    def _get_text_color_declaration_block(self):  # Color
        return get_text_color_declaration_block(self._text_color)

    def _get_hover_text_color_declaration_block(self):  # Hover Color
        return get_text_color_declaration_block(self._hover_text_color)

    def _get_marked_text_color_declaration_block(self):  # Marked Color
        return get_text_color_declaration_block(self._marked_text_color)

    def _get_disabled_text_color_declaration_block(self):  # Disabled Color
        return get_text_color_declaration_block(self._disabled_text_color)

    def _get_corner_declaration_block(self):  # Corner Radius (Round Corner)
        return get_corner_declaration_block(self._radius)

    def _get_marked_corner_declaration_block(self):  # Marked Corner Radius
        return get_corner_declaration_block(self._radius)

    def _get_disabled_corner_declaration_block(self):  # Disabled Corner Radius
        return get_corner_declaration_block(self._radius)

    def _get_padding_declaration_block(self):
        return get_padding_declaration_block(self._padding)

    def _get_disabled_background_color_declaration_block(self):
        return get_background_color_declaration_block(
                self._disabled_background_color)
    #endregion

    # region Rule Sets
    def _get_default_rule_set(self):
        return get_rule_set(
                self._get_selector(),[
                    self._get_background_color_declaration_block(),
                    self._get_outline_declaration_block(),
                    self._get_text_color_declaration_block(),
                    self._get_corner_declaration_block(),
                    self._get_padding_declaration_block()])

    def _get_marked_default_rule_set(self):
        return get_rule_set(
                self._get_selector(),[
                    self._get_background_color_declaration_block(),
                    self._get_marked_outline_declaration_block(),
                    self._get_marked_corner_declaration_block(),
                    self._get_marked_text_color_declaration_block(),
                    self._get_padding_declaration_block()])

    def _get_hover_rule_set(self):
        return get_rule_set(self._get_hover_selector(), [
            self._get_hover_background_declaration_block(),
            self._get_hover_text_color_declaration_block()])

    def _get_checked_rule_set(self):
        return get_rule_set(
                self._get_checked_selector(), [
                    self._get_checked_background_declaration_block(),
                    self._get_checked_outline_declaration_block(),
                    self._get_corner_declaration_block(),
                    self._get_text_color_declaration_block()])

    def _get_marked_checked_rule_set(self):
        return get_rule_set(
                self._get_checked_selector(), [
                    self._get_marked_background_declaration_block(),
                    self._get_marked_outline_declaration_block(),
                    self._get_marked_corner_declaration_block(),
                    self._get_text_color_declaration_block()])

    def _get_disabled_rule_set(self):
        return get_rule_set(
                self._get_disabled_selector(), [
                    self._get_disabled_background_color_declaration_block(),
                    self._get_disabled_outline_declaration_block(),
                    self._get_disabled_corner_declaration_block(),
                    self._get_disabled_text_color_declaration_block()])
    # endregion

    # region StyleSheets
    def _get_default_style_sheet(self):
        return get_style_sheet_from_rule_sets([
            self._get_default_rule_set(),
            self._get_hover_rule_set()])

    def _get_marked_style_sheet(self):
        return get_style_sheet_from_rule_sets([
            self._get_marked_default_rule_set(),
            self._get_hover_rule_set(),
            self._get_marked_checked_rule_set()])

    def _get_clickable_style_sheet(self):
        return get_style_sheet_from_rule_sets([
            self._get_default_rule_set(),
            self._get_hover_rule_set(),
            self._get_checked_rule_set()])

    def _get_style_sheet(self):
        if self._marked:
            return self._get_marked_style_sheet()
        elif self._clickable:
            return self._get_clickable_style_sheet()
        else:
            return self._get_default_style_sheet()
    # endregion
