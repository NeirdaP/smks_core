from pathlib import Path

from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import (init_directory,
                                            get_typed_data_directory)
from smks_core.src.pipe.file_paths import get_latest_file_path_from_directory

from smks_core.src.pymonk.core.data_types import (SKIN_DATA_TYPE,
                                                  ANIMS_SHAPE_DATA_TYPE,
                                                  GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                                  GUIDES_DATA_TYPE,
                                                  ASSET_STRUCTURE_DATA_TYPE,
                                                  PymonkDataType)
from smks_core.src.python.object_types import check_type


class PymonkPipeFacade:
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._assets = []
            # cls._root_limb_loader = LazyRootLimbModelsLoader()  # singleton
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init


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

    def get_latest_data_file_path(self, data_type: PymonkDataType,
                                  asset_data_directory: Path,
                                  task_name: str):
        directory = self._get_directory(data_type.name,
                asset_data_directory=asset_data_directory,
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
    @staticmethod
    def _get_directory(data_type_name: str, task_name: TaskType,
                       asset_data_directory=None):
        check_type(data_type_name, str, 'data_type_name')
        typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                        task_name,
                                                        data_type_name)
        return init_directory(typed_data_directory)
    # endregion
