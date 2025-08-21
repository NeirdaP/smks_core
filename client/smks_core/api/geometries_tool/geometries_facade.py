from smks_core.api.geometries_tool._geometries_controller import (
    GeometriesController)
from smks_core.api.geometries_tool._geometries_model import GeometriesModel
from smks_core.src.qt.dialogs.geometries_dialog import GeometriesMayaWidget


class GeometriesFacade:
    def __init__(self):
        self._model = GeometriesModel()
        self._view = GeometriesMayaWidget()
        self._controller = GeometriesController(self._model, self._view)

    def run(self):
        self._controller.run()
