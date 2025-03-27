from qtpy.QtCore import QEvent
from qtpy.QtWidgets import QLineEdit

from smks_core.src.logging import LOGGER
from smks_core.src.qt.utils import CustomPalette
from supa.lib.py_tools.features.path_manager.palette_utils import \
    get_color_from_path


class CustomLineEdit(QLineEdit):
    """
    Custom Line Edit that changes color depending on its text value.
    Turns Green when text value is ans existing file path and Red otherwise.
    """

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    def changeEvent(self, event):
        """Set Disabled Override."""
        super().changeEvent(event)
        if event.type() is QEvent.Type.EnabledChange:
            LOGGER.debug('EnabledChange detected!')
            if self.isEnabled():
                self._update_palette()
                self.setReadOnly(False)
            else:
                self._update_palette()
                self.setReadOnly(True)
        else:
            LOGGER.debug('event type: {}'.format(event.type()))

    def _update_text(self, text):
        LOGGER.debug('text: {}'.format(text))
        LOGGER.debug('self.text(): {}'.format(self.text()))
        self._update_palette()

    def _get_palette(self):
        color = get_color_from_path(self.text(), self.isEnabled())
        return CustomPalette(color).get()

    def _update_palette(self):
        LOGGER.debug('Updating palette...')
        self.setPalette(self._get_palette())

    def setText(self, text):
        super().setText(text)
        self._update_text(text)

    def set_controller(self, controller):
        """
        TODO - Use signals instead of set_controller method
        Args:
            controller:

        Returns:

        """
        self._controller = controller
        self.textChanged.connect(self._update_palette)
