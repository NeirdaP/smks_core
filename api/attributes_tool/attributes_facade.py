from smks_core.api.attributes_tool._attributes_model import AttributesModel
from smks_core.src.qt.dialogs.attributes_maya_widget import (
    AttributesMayaWidget)
from smks_core.api.attributes_tool._attributes_controller import (
    AttributesController)


class AttributesToolFacade:
    """Facade class"""

    def __init__(self):
        self._model = AttributesModel()
        self._view = AttributesMayaWidget()
        self._controller = AttributesController(self._model, self._view)

    def run(self):
        self._controller.run()
