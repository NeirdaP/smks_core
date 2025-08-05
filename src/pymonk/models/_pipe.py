from smks_core.src.logging.singletons import LOGGER

from smks_core.src.pipe.directories import get_asset_data_directory

from smks_core.src.pipe.utils import get_project_name, get_task_type

from smks_core.src.pymonk.core.asset_data_paths.files import (
    get_latest_guides_matrix_data_file_path,
    get_latest_guide_joints_shape_data_file_path)
from smks_core.src.pymonk.core.asset_data_paths.directories import (
    get_asset_structure_data_directory, get_guides_matrix_data_directory,
    get_guide_joints_shape_data_directory, get_anims_shape_data_directory)


class PymonkPipeModel:
    def __init__(self):
        self._asset_data_directory = None
        self._project_name = None
        self._task_name = None
        self._asset_structure_data_directory = None
        self._anim_shape_data_directory = None
        self._guide_joints_shape_data_directory = None
        self._guide_matrix_data_directory = None

    @property
    def asset_data_directory(self):
        if not self._asset_data_directory:
            LOGGER.info(f'Initializing asset_data_directory...')
            self._asset_data_directory = get_asset_data_directory()
        LOGGER.info(f'self._asset_data_directory: '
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
            self._task_name = get_task_type()
        else:
            LOGGER.info(f'Returning stored task_name: {self._task_name}')
        return self._task_name

    @property
    def asset_structure_data_directory(self):
        if self._asset_structure_data_directory is None:
            dir_path = get_asset_structure_data_directory(
                    self.asset_data_directory, self.task_name)
            self._asset_structure_data_directory = dir_path
        LOGGER.info(f'self._asset_structure_data_directory: '
                    f'{self._asset_structure_data_directory}')
        return self._asset_structure_data_directory

    @property
    def guides_matrix_data_directory(self):
        if self._guide_matrix_data_directory is None:
            return get_guides_matrix_data_directory(self.asset_data_directory,
                                                    self.task_name)

    @property
    def guide_joints_shape_data_directory(self):
        if self._guide_joints_shape_data_directory is None:
            dir_path = get_guide_joints_shape_data_directory(
                    self.asset_data_directory, self.task_name)
            self._guide_joints_shape_data_directory = dir_path
        return self._guide_joints_shape_data_directory

    @property
    def anim_shape_data_directory(self):
        if self._anim_shape_data_directory is None:
            dir_path = get_anims_shape_data_directory(
                    self.asset_data_directory, self.task_name)
            self._anim_shape_data_directory = dir_path
        return self._anim_shape_data_directory

    @property
    def latest_guides_matrix_data_file_path(self):
        return get_latest_guides_matrix_data_file_path(
                self.asset_data_directory, self.task_name)

    @property
    def latest_guide_joints_shape_data_file_path(self):
        return get_latest_guide_joints_shape_data_file_path(
                self.asset_data_directory, self.task_name)
