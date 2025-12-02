from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pipe.enums import TaskType, DataTypesExtension
from smks_core.src.pipe.api import (
    get_best_item_file_path, get_asset_task_skinning_data_directory_from_pipe)
from smks_core.src.smks_utils.files import check_file_exists
from smks_core.src.smks_utils.python.time import measure_elapsed_time
from smks_core.src.qt.blocks.skin_export_widget._model import _SkinExportModel
from smks_core.src.qt.blocks.skin_export_widget._view import _SkinExportWidget

from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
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

    @show_error_dialog
    def _import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        LOGGER.info('Importing skin...')

    @show_error_dialog
    @measure_elapsed_time
    def export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """

        if check_file_exists(self._model.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            confirm_dialog = RoundedConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        self._model.export_skin()

    @show_error_dialog
    def _handle_deformable_item_changed(self, item_change: ItemChange):
        deformable_item = item_change.value
        LOGGER.info('Handling deformable item changed...')
        LOGGER.info(f'deformable_item: {deformable_item}')
        # skin_data_directory = get_skin_data_directory(task_type=TaskType.RIG,
        #                                               data_type=DataType.SKIN)
        skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
                TaskType.RIG)
        item_path = get_best_item_file_path(
                skin_data_directory, deformable_item, DataTypesExtension.SKIN,
                increment_state=False)
        self._view.set_item_path(item_path)
