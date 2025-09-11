# Standard Libraries
from pathlib import Path

# Pymel
from pymel.core.nodetypes import Transform

# Core
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe
from smks_core.src.pipe.enums import TaskType, DataTypesExtension
from smks_core.src.pipe.data_types import get_data_type_from_name, RigDataType
from smks_core.src.pipe.api import (
    retrieve_asset_data_directory_from_pipe, resolve_item_data_directory,
    get_initialized_pipe_directory,
    get_asset_task_skinning_data_directory_from_pipe)

# Core - Files
from smks_core.src.api import get_latest_data_file_path
from smks_core.src.files.versionning import (
    get_latest_file_path_from_directory)


class _FilePathModel:
    def __init__(self):
        self._geometry = None
        self._default_file_path = None
        self._file_path = None

        self._scene_type = None
        self._version = None

        # self._pipe_facade = PymonkPipeFacade()

    @property
    def asset_data_directory(self):
        return retrieve_asset_data_directory_from_pipe()

    @property
    def default_file_path(self) -> Path:
        return self._default_file_path

    @property
    def file_path(self) -> Path:
        if not self._file_path:
            return self.default_file_path
        return self._file_path
        # return self.view.file_path

    @property
    def data_type(self):
        scene_type = self._scene_type
        if not scene_type:
            raise ValueError(f'Expected scene_type, got: {scene_type}')
        LOGGER.info(f'Getting data_type from scene_type: {scene_type}...')
        data_type = get_data_type_from_name(scene_type)
        return data_type

    @property
    def default_dirname(self) -> Path:
        return self.default_file_path.parent

    def reset_file_path_to_default(self):
        self._file_path = self.default_file_path
        return self.file_path

    def get_default_file_path(self):
        geometry = self._geometry
        if not geometry:
            return Path()
        # asset_data_directory = get_asset_data_directory()
        # asset_data_directory = self.asset_data_directory
        scene_type = self._scene_type
        version = self._version
        # LOGGER.info(f'asset_data_directory: {asset_data_directory}')
        LOGGER.info(f'scene_type: {scene_type}')
        LOGGER.info(f'version: {version}')
        LOGGER.info(f'geometry: {geometry}')

        # skin_data_directory = get_skin_data_directory(TaskType.RIG,
        #                                               DataType.SKIN)
        skin_data_directory = (
            get_asset_task_skinning_data_directory_from_pipe(TaskType.RIG))
        item_data_dir = resolve_item_data_directory(skin_data_directory, geometry)
        LOGGER.info(f'item_data_dir: {item_data_dir}')
        ext = DataTypesExtension.SKIN
        latest_file_path = get_latest_file_path_from_directory(item_data_dir,
                                                               ext)
        LOGGER.info(f'latest_file_path: {latest_file_path}')
        return latest_file_path
        # return get_default_versioned_file_path(asset_data_directory,
        #                                        scene_type,
        #                                        version=version,
        #                                        item=item)

    def set_scene_type(self, scene_type):
        if not scene_type:
            raise ValueError(f'Expected scene_type, got: {scene_type}')
        self._scene_type = scene_type

        data_type = self.data_type
        if not data_type:
            raise ValueError(f'Expected data_type, got: {data_type}')

        asset_data_directory = None
        task_name = None
        directory = get_initialized_pipe_directory(
                data_type.name, asset_data_directory=asset_data_directory,
                task_type=task_name)
        self._default_file_path = get_latest_file_path_from_directory(
                directory, data_type.ext)

    def set_version(self, version_name):
        self._version = version_name
        data_type: RigDataType = self.data_type
        asset_data_directory: Path = NotImplementedError('Please implement')
        task_type: TaskType = NotImplementedError('Please implement')
        self._default_file_path = get_latest_data_file_path(
                data_type,
                asset_data_directory=asset_data_directory,
                task_type=task_type)
        self._update_file_path_from_default()

    def set_default_file_path(self, file_path: Path):
        self._default_file_path = file_path

    def set_file_path(self, file_path: Path):
        self._file_path = file_path

    def set_skin_cluster_geometry(self, geometry: Transform):
        LOGGER.info(f'geometry: {geometry}')
        self._geometry = geometry
        # self.update_default_file_path_line(self._item)
        LOGGER.info(f'self.geometry: {self._geometry}')
        if self._geometry is not None:
            self._default_file_path = self.get_default_file_path()
        self._update_file_path_from_default()
