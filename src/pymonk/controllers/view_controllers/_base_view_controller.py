from logging import Logger
from pathlib import Path
from typing import Union

from smks_core.src.exceptions import UserPathError
from smks_core.src.logging.report import Report
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.skinning_facade import SkinningFacade
from smks_core.src.maya.ui.dialogs import (get_existing_file_path_from_user,
                                           get_any_file_path_from_user)
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.python.file_paths.versionning import \
    get_incremented_file_path
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from smks_core.src.pymonk.views.actorize_maya_widget import ActorizeMayaWidget


class _PymonkBaseViewController:
    """
    Concern: Regrouping  all shared properties and methods used by
    ViewController classes.
    """

    def __init__(self,
                 model: PymonkEditableModel,
                 view: ActorizeMayaWidget,
                 report: Report,
                 logger: Logger):
        self._model = model
        self._view = view
        self._report = report
        self._logger = logger

        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()

        self._assets_facade = AssetsFacade()

        self._skinning = SkinningFacade()

    @property
    def view(self):
        return self._view

    @property
    def logger(self):
        return self._logger

    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    @property
    def _asset_structure_data_directory(self):
        return self._model.pipe.asset_structure_data_directory

    def get_existing_file_path_from_user(
            self, starting_directory: Union[str, Path]=None):
        try:
            return get_existing_file_path_from_user(
                    starting_directory=starting_directory)
        except UserPathError as e:
            self.logger.error(str(e))
            raise e

    def get_any_file_path_from_user(
            self, starting_directory: Union[str, Path]=None):
        try:
            return get_any_file_path_from_user(
                    starting_directory=starting_directory)
        except UserPathError as e:
            self.logger.error(str(e))

    def get_shape_data_export_file_path(self, data_directory: Path,
                                        auto: bool):
        if not data_directory:
            raise NotADirectoryError(f'Expected data_directory, got: '
                                     f'{data_directory}. File writing '
                                     f'aborted.')
        if auto:
            file_path = get_incremented_file_path(data_directory,
                                                  DataTypesExtension.SHAPES)
        else:
            file_path = self.get_any_file_path_from_user(data_directory)
        return file_path
