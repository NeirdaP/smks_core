from smks_core.api.display_tool._display_controller import DisplayController
from smks_core.api.display_tool._display_model import DisplayModel
from smks_core.src.qt.widgets.display_widget import DisplayMayaWidget


class DisplayToolFacade:
    def __init__(self):
        self._model = DisplayModel()
        self._view = DisplayMayaWidget(self._model)
        self._controller = DisplayController(self._model, self._view)

    def run(self):
        self._controller.run()
