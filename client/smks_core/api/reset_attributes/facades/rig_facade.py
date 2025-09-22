from smks_core.api.reset_attributes._model import ResetAttributesModel
from smks_core.api.reset_attributes.controllers.rig_controller import (
    ResetAttributesRigController)
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesRigMayaWidget)


class ResetAttributesRigToolFacade:
    def __init__(self):
        self._model = ResetAttributesModel()
        self._view = ResetAttributesRigMayaWidget()
        self._controller = ResetAttributesRigController(self._model,
                                                        self._view)

    def run(self):
        self._controller.run()