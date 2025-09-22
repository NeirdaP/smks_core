# Core - Api
from smks_core.api.reset_attributes.controllers.controller import (
    ResetAttributesController)
from smks_core.api.reset_attributes._model import ResetAttributesModel

# Core - Qt
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesMayaWidget)


class ResetAttributesToolFacade:
    """Facade class"""

    def __init__(self):
        self._model = ResetAttributesModel()
        self._view = ResetAttributesMayaWidget()
        self._controller = ResetAttributesController(self._model, self._view)

    def run(self):
        self._controller.run()
