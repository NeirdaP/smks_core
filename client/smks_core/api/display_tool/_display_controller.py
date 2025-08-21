from smks_core.api.display_tool._display_model import DisplayModel
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.dialogs.display_dialog import DisplayMayaWidget


class DisplayController:
    def __init__(self, model: DisplayModel, view: DisplayMayaWidget):
        self._model = model
        self._view = view

        self._signals_to_slots = {}
        connect_signals_to_slots(self._signals_to_slots)

    def run(self):
        self._view.show()
