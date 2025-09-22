from smks_core.api.reset_attributes._model import ResetAttributesModel
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesRigMayaWidget)
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class ResetAttributesRigController:
    def __init__(self, model: ResetAttributesModel,
                 view: ResetAttributesRigMayaWidget):
        self._view = view
        self._model = model

        self._signals_to_slots = {
            view.store_reset_data_clicked: self.store_reset_data,
            view.query_reset_data_clicked: self.query_reset_data,
        }
        connect_signals_to_slots(self._signals_to_slots)

    @property
    def model(self) -> ResetAttributesModel:
        return self._model

    @property
    def view(self) -> ResetAttributesRigMayaWidget:
        return self._view

    def store_reset_data(self):
        pass

    def query_reset_data(self):
        pass



class ResetAttributesRigToolFacade:
    def __init__(self):
        self._model = ResetAttributesModel()
        self._view = ResetAttributesRigMayaWidget()
        self._controller = ResetAttributesRigController(self._model,
                                                        self._view)

    def run(self):
        self._controller.run()