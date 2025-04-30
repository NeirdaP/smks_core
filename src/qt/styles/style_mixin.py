from qtpy.QtWidgets import QWidget

from smks_core.src.qt.styles.utils import (
    get_background_color_declaration_block, get_outline_declaration_block,
    get_text_color_declaration_block, get_corner_declaration_block,
    get_padding_declaration_block, get_hover_selector, get_pressed_selector,
    get_focus_selector, get_disabled_selector, get_checked_selector,
    get_selector, get_style_sheet_from_rule_sets, get_rule_set)


class StyleMixin:
    """
    Mixin that should be added to QWidget subclasses to handle their stylesheet
    """
    _WIDGET_TYPE = None

    # General
    _BACKGROUND_COLOR = None
    _TEXT_COLOR = None
    _OUTLINE_WIDTH = None
    _OUTLINE_STYLE = None
    _OUTLINE_COLOR = None
    _RADIUS: int = None
    _PADDING: int = None

    # Hover
    _HOVER_BACKGROUND_COLOR = None
    _HOVER_TEXT_COLOR = None

    # Checked
    _CHECKED_BACKGROUND_COLOR = None
    _CHECKED_OUTLINE_WIDTH = None
    _CHECKED_OUTLINE_STYLE = None
    _CHECKED_OUTLINE_COLOR = None

    # Marked
    _MARKED_BACKGROUND_COLOR = None
    _MARKED_OUTLINE_WIDTH: int = None
    _MARKED_OUTLINE_STYLE: str = None
    _MARKED_OUTLINE_COLOR = None
    _MARKED_TEXT_COLOR = None

    # Disabled
    _DISABLED_TEXT_COLOR = None
    _DISABLED_BACKGROUND_COLOR = None
    _DISABLED_OUTLINE_WIDTH = None
    _DISABLED_OUTLINE_STYLE = None
    _DISABLED_OUTLINE_COLOR = None

    def __init__(self: QWidget, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_style_sheet = self.styleSheet()  # store original sheet
        self._clickable = False  # Custom flag to track clickability
        self._marked = False
        self.update_style()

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
        return get_selector(self._WIDGET_TYPE)

    def _get_hover_selector(self):
        return get_hover_selector(self._WIDGET_TYPE)

    def _get_pressed_selector(self):
        return get_pressed_selector(self._WIDGET_TYPE)

    def _get_checked_selector(self):
        return get_checked_selector(self._WIDGET_TYPE)

    def _get_disabled_selector(self):
        return get_disabled_selector(self._WIDGET_TYPE)

    def _get_focus_selector(self):
        return get_focus_selector(self._WIDGET_TYPE)
    # endregion

    # region Declaration Blocks
    def _get_background_color_declaration_block(self):
        return get_background_color_declaration_block(self._BACKGROUND_COLOR)

    def _get_hover_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._HOVER_BACKGROUND_COLOR)

    def _get_marked_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._MARKED_BACKGROUND_COLOR)

    def _get_checked_background_declaration_block(self):
        return get_background_color_declaration_block(
                self._CHECKED_BACKGROUND_COLOR)

    def _get_outline_declaration_block(self):
        return get_outline_declaration_block([self._OUTLINE_WIDTH,
                                              self._OUTLINE_STYLE,
                                              self._OUTLINE_COLOR])

    def _get_checked_outline_declaration_block(self):
        return get_outline_declaration_block([self._CHECKED_OUTLINE_WIDTH,
                                              self._CHECKED_OUTLINE_STYLE,
                                              self._CHECKED_OUTLINE_COLOR])

    def _get_marked_outline_declaration_block(self):
        return get_outline_declaration_block([self._MARKED_OUTLINE_WIDTH,
                                              self._MARKED_OUTLINE_STYLE,
                                              self._MARKED_OUTLINE_COLOR])

    def _get_disabled_outline_declaration_block(self):
        return get_outline_declaration_block([self._DISABLED_OUTLINE_WIDTH,
                                             self._DISABLED_OUTLINE_STYLE,
                                             self._DISABLED_OUTLINE_COLOR])

    def _get_text_color_declaration_block(self):  # Color
        return get_text_color_declaration_block(self._TEXT_COLOR)

    def _get_hover_text_color_declaration_block(self):  # Hover Color
        return get_text_color_declaration_block(self._HOVER_TEXT_COLOR)

    def _get_marked_text_color_declaration_block(self):  # Marked Color
        return get_text_color_declaration_block(self._MARKED_TEXT_COLOR)

    def _get_disabled_text_color_declaration_block(self):  # Disabled Color
        return get_text_color_declaration_block(self._DISABLED_TEXT_COLOR)

    def _get_corner_declaration_block(self):  # Corner Radius (Round Corner)
        return get_corner_declaration_block(self._RADIUS)

    def _get_marked_corner_declaration_block(self):  # Marked Corner Radius
        return get_corner_declaration_block(self._RADIUS)

    def _get_disabled_corner_declaration_block(self):  # Disabled Corner Radius
        return get_corner_declaration_block(self._RADIUS)

    def _get_padding_declaration_block(self):
        return get_padding_declaration_block(self._PADDING)

    def _get_disabled_background_color_declaration_block(self):
        return get_background_color_declaration_block(
                self._DISABLED_BACKGROUND_COLOR)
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
