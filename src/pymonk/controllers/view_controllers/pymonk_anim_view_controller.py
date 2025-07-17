from logging import Logger

from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller\
    import PymonkViewController
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from smks_core.src.pymonk.views.anim_maya_widget import AnimMayaWidget
from smks_core.src.python.observer_pattern import connect_signals_to_slots


class PymonkAnimViewController(PymonkViewController):

    def __init__(self,
                 model: PymonkEditableModel,
                 view: AnimMayaWidget,
                 logger: Logger):
        super().__init__(model, view, logger)

        self._signal_to_slot_dict = {
            view.lod_value_changed: self._set_lod_value, }
        connect_signals_to_slots(self._signal_to_slot_dict)
