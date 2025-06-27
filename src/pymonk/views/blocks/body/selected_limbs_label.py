from qtpy.QtGui import QPalette, QColor
from qtpy.QtWidgets import QLabel

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER


class SelectedLimbsLabel(QLabel):
    """SelectedLimbsLabel Class."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # self = QtWidgets.QLabel()

    # Private -----------------------------------------------------------------
    def _update_selection_text(self, amount, selected_limbs_name):
        """Update text and color of the selection label."""
        palette = QPalette()
        selection_text = '{} limb{} selected'.format(
            amount, 's' * (amount > 1))
        self.setText(selection_text)
        tooltip = None
        if selected_limbs_name:
            tooltip = '\n'.join(selected_limbs_name)
        self.setToolTip(tooltip)
        color = QColor(230, 100, 0)
        if amount:
            color = QColor(0, 230, 100)
        palette.setColor(QPalette.WindowText, color)
        self.setPalette(palette)

    # Public ------------------------------------------------------------------
    def set_selected_limbs(self, selected_limbs):
        """set current selection and update widgets accordingly."""
        limb_names = []
        LOGGER.debug('Getting limb_names...')
        for limb in selected_limbs:
            LOGGER.debug('{}- {}'.format(SPACE, limb))
            limb_name = self.controller.get_limb_name(limb)
            LOGGER.debug('{}limb_name: {}'.format(SPACE * 2, limb_name))
            limb_names.append(limb_name)
        LOGGER.debug('limb_names: {}'.format(limb_names))
        self._update_selection_text(len(selected_limbs), limb_names)
