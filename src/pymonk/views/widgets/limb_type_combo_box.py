from qtpy.QtCore import Signal

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.limbs.settings.utils import (
    get_limb_settings_names)
from smks_core.src.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LimbTypeComboBox(AbstractComboBox):
    type_changed = Signal(str)

    @staticmethod
    def get_icon(limb):
        return SmartIcon(limb)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.items = get_limb_settings_names()
        self.set_items()

        self.currentIndexChanged.connect(self._emit_type_changed)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.type_changed

    def set_items(self):
        for item in self.items:
            self.addItem(self.get_icon(item), item.capitalize())

    def get(self):
        LOGGER.info('Getting value from LimbTypeComboBox...')
        LOGGER.info(f'self.currentText().lower(): '
                    f'{self.currentText().lower()}')
        return self.currentText().lower()

    def _emit_type_changed(self, index):
        self.type_changed.emit(self.items[index])
