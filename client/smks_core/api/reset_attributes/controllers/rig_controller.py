from smks_core.api.reset_attributes._model import ResetAttributesModel
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.maya.core.nodes.attributes.reset_utils import (
    get_stored_reset_attr_data)
from smks_core.src.pymel.core.nodes.selection import get_selected_transforms
from smks_core.src.pymel.core.nodes.attributes.utils import \
    store_items_reset_attr_data
from smks_core.src.qt.dialogs.info_dialog import InfoDialog
from smks_core.src.qt.dialogs.reset_attributes_widget import (
    ResetAttributesRigMayaWidget)
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class ResetAttributesRigController:
    def __init__(self, model: ResetAttributesModel,
                 view: ResetAttributesRigMayaWidget):
        self._view = view
        self._model = model

        self._signals_to_slots = {
            view.store_reset_data_clicked: self._store_reset_data,
            view.query_reset_data_clicked: self._query_reset_data,
        }
        connect_signals_to_slots(self._signals_to_slots)

    @property
    def model(self) -> ResetAttributesModel:
        return self._model

    @property
    def view(self) -> ResetAttributesRigMayaWidget:
        return self._view

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    # region Public Properties
    def run(self):
        self.view.show()
    # endregion

    # region Private Methods
    def _store_reset_data(self):
        """Store reset data values."""
        LOGGER.debug('self.selected_transforms: {}'.format(
                self.selected_transforms))
        store_items_reset_attr_data(self.selected_transforms)

    def _query_reset_data(self):
        """Query reset data stored on selected items."""
        for item in self.selected_transforms:
            reset_attrs_data = get_stored_reset_attr_data(f'{item}')
            message = ''
            if reset_attrs_data:
                for key, value in sorted(reset_attrs_data.items()):
                    line = f'{get_(1)}{key}: {value}'
                    message += f'\n{line}'
                    LOGGER.info(line)
            info_dialog = InfoDialog(message)
            info_dialog.exec_()
    # endregion
