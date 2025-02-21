from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import (get_asset_data_directory,
                                            get_typed_data_directory,
                                            init_directory)
from smks_core.src.pipe.file_paths import get_latest_file_path_from_directory
from smks_core.src.pipe.tools import get_project_name, get_task_name
from smks_core.src.pymonk.data_types import (PymonkDataType, SKIN_DATA_TYPE,
                                         GUIDES_DATA_TYPE,
                                         ASSET_STRUCTURE_DATA_TYPE,
                                         GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                         ANIMS_SHAPE_DATA_TYPE)
from smks_core.src.python.object_types import check_type


class PymonkPipeController(object):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """

    def __init__(self):
        super().__init__()
        self._asset_data_directory = None
        self._project_name = None
        self._task_name = None

    # region Properties
    @property
    def asset_data_directory(self):
        if not self._asset_data_directory:
            LOGGER.info(f'Initializing asset_data_directory: '
                        f'{self._asset_data_directory}')
            self._asset_data_directory = get_asset_data_directory()
        else:
            LOGGER.info(f'Returning stored asset_data_directory: '
                        f'{self._asset_data_directory}')
        return self._asset_data_directory

    @property
    def project_name(self):
        if not self._project_name:
            LOGGER.info(f'Initializing project_name: {self._project_name}')
            self._project_name = get_project_name()
        else:
            LOGGER.info(f'Returning stored project_name: {self._project_name}')
        return self._project_name

    @property
    def task_name(self):
        if not self._task_name:
            LOGGER.info(f'Initializing task_name: {self._task_name}')
            self._task_name = get_task_name()
        else:
            LOGGER.info(f'Returning stored task_name: {self._task_name}')
        return self._task_name
    # endregion

    # region Public Methods
    def get_asset_structure_data_directory(self, asset_data_directory,
                                           task_name):
        return self._get_directory(ASSET_STRUCTURE_DATA_TYPE.name,
                                   asset_data_directory=asset_data_directory,
                                   task_name=task_name)

    def get_guides_matrix_data_directory(self, asset_data_directory,
                                         task_name):
        return self._get_directory(GUIDES_DATA_TYPE.name,
                                   asset_data_directory=asset_data_directory,
                                   task_name=task_name)

    def get_guide_joints_shape_data_directory(self, asset_data_directory,
                                              task_name):
        return self._get_directory(GUIDE_JOINTS_SHAPE_DATA_TYPE.name,
                                   asset_data_directory=asset_data_directory,
                                   task_name=task_name)

    def get_anims_shape_data_directory(self, asset_data_directory, task_name):
        return self._get_directory(ANIMS_SHAPE_DATA_TYPE.name,
                                   asset_data_directory=asset_data_directory,
                                   task_name=task_name)

    def get_skin_data_file_directory(self, asset_data_directory, task_name):
        return self._get_directory(SKIN_DATA_TYPE.name,
                                   asset_data_directory=asset_data_directory,
                                   task_name=task_name)

    #  ___         ___     __       ___       __
    # |__  | |    |__     |__)  /\   |  |__| /__`
    # |    | |___ |___    |    /~~\  |  |  | .__/
    #
    def get_latest_data_file_path(self, data_type: PymonkDataType,
                                  asset_data_directory: Path, task_name: str):
        directory = self._get_directory(
                data_type.name, asset_data_directory=asset_data_directory,
                task_name=task_name)
        return get_latest_file_path_from_directory(directory, data_type.ext)

    def get_asset_structure_data_file_path(self, asset_data_directory: Path,
                                           task_name: str):
        return self.get_latest_data_file_path(ASSET_STRUCTURE_DATA_TYPE,
                                              asset_data_directory, task_name)

    def get_guides_matrix_data_file_path(self, asset_data_directory: Path,
                                         task_name: str):
        return self.get_latest_data_file_path(GUIDES_DATA_TYPE,
                                              asset_data_directory, task_name)

    def get_guide_joints_shape_data_file_path(self,
                                              asset_data_directory: Path,
                                              task_name: str):
        return self.get_latest_data_file_path(GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                              asset_data_directory, task_name)

    def get_anims_shape_data_file_path(self, asset_data_directory: Path,
                                       task_name: str):
        return self.get_latest_data_file_path(ANIMS_SHAPE_DATA_TYPE,
                                              asset_data_directory, task_name)

    def get_skin_data_file_path(self, asset_data_directory: Path,
                                task_name: str):
        return self.get_latest_data_file_path(SKIN_DATA_TYPE,
                                              asset_data_directory, task_name)
    # endregion

    # region Private Methods
    def _get_directory(self, data_type_name: str, asset_data_directory=None,
                       task_name=None):
        check_type(data_type_name, str, 'data_type_name')
        if task_name is None:
            task_name = self.task_name if self.task_name else TaskType.RIG
        typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                        task_name,
                                                        data_type_name)
        return init_directory(typed_data_directory)
    # endregion
