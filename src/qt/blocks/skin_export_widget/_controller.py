from smks_core.src.logging import LOGGER
from smks_core.src.pipe.config import DataTypesExtension, TaskType, DataType
from smks_core.src.pipe.directories import get_skin_data_directory
from smks_core.src.pipe.skinning import get_best_item_file_path
from smks_core.src.qt.blocks.skin_export_widget._model import _SkinExportModel
from smks_core.src.qt.blocks.skin_export_widget._view import _SkinExportWidget
from smks_core.src.qt.signals import ItemChange


class _SkinExportController:
    def __init__(self, model: _SkinExportModel, view: _SkinExportWidget):
        self._model = model
        self._view = view
        self._view.deformable_item_changed.connect(
                self._handle_deformable_item_changed)

    @property
    def incremental_export(self):
        return self._model.incremental_export

    def _handle_deformable_item_changed(self, item_change: ItemChange):
        deformable_item = item_change.value
        LOGGER.info('Handling deformable item changed...')
        LOGGER.info(f'deformable_item: {deformable_item}')
        skin_data_directory = get_skin_data_directory(task_name=TaskType.RIG,
                                                      data_type=DataType.SKIN)
        item_path = get_best_item_file_path(
                skin_data_directory, deformable_item, DataTypesExtension.SKIN,
                increment_state=False)
        self._view.set_item_path(item_path)
