from qtpy.QtGui import QPalette, QFont
from qtpy.QtWidgets import QLabel

from smks_core.src.pymonk.views.colors import UiColors
from smks_core.src.pymonk.views.utils import get_message_from_limbs_and_guides


class SelectionLabel(QLabel):
    """SelectedLimbsLabel Class."""

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # Set italic font
        font = QFont()
        font.setItalic(True)
        self.setFont(font)

        # Set text color using stylesheet
        # self.setStyleSheet("color: grey;")

    # region Public Methods
    def set_selection(self, limbs, guides, nodes):
        """set current selection and update widgets accordingly."""
        self._update_text(limbs, guides, nodes)
        self._update_color(nodes)
        self._update_tooltip(nodes)
    # endregion

    # region Private Methods
    def _update_text(self, limbs, guides, nodes):
        """Update text and color of the selection label."""
        # Text
        message = get_message_from_limbs_and_guides(limbs, guides, nodes)
        self.setText(message)

    def _update_color(self, nodes):
        palette = QPalette()
        if len(nodes):
            palette.setColor(QPalette.WindowText, UiColors.HIGHLIGHT.value)
        else:
            palette.setColor(QPalette.WindowText, UiColors.DISABLED.value)
        self.setPalette(palette)

    def _update_tooltip(self, nodes):
        tooltip = None
        if nodes:
            tooltip = '\n'.join([f'{_}' for _ in nodes])
        self.setToolTip(tooltip)
    # endregion
