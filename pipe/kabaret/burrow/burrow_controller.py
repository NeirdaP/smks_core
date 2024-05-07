from collections import namedtuple

from smks_core.pipe._abstract_pipe_controller import AbstractPipeController
from smks_core.pipe.kabaret.burrow.assets import get_asset_name

from smks_core.pipe.kabaret.burrow.projects import (get_project_from_task,
                                                    get_project_name, )
from smks_core.pipe.kabaret.burrow.tasks import (get_current_task,
                                                 get_asset_from_task,
                                                 get_task_name, )
from smks_core.pipe.directories import (get_asset_data_directory,
                                        _get_typed_data_directory, )
from smks_core.pipe.file_paths import get_latest_file_path_from_directory
from smks_core.pipe.config import (TaskType, ASSET_STRUCTURE_DATA_TYPE,
                                   GUIDES_DATA_TYPE, SHAPES_DATA_TYPE,
                                   SKIN_DATA_TYPE, )


class BurrowController(AbstractPipeController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """

    def __init__(self):
        super().__init__()
        self._current_task = get_current_task()
        self._project = get_project_from_task(self.current_task)
        self._asset = get_asset_from_task(self.current_task)

    @property
    def project(self):
        return self._project

    @property
    def asset(self):
        """
        Returns (Kabaret Asset): Kabaret asset from current task
        """
        return self._asset

    @property
    def current_task(self):
        """
        Returns (Kabaret Task):
        """
        return self._current_task

    @property
    def project_name(self):
        project = self.project
        return get_project_name(project) if project else None

    @property
    def asset_name(self):
        """
        Get asset name from current Maya Kabaret Scene
        """
        asset = self.asset
        return get_asset_name(asset) if asset else None

    @property
    def task_name(self):
        current_task = self.current_task
        return get_task_name(current_task) if current_task else None

    @property
    def asset_data_directory(self):
        return get_asset_data_directory()

    def _get_directory(self, data_type):
        assert isinstance(data_type, str), (f'Expected str, got : '
                                            f'{type(data_type)}')
        task_name = self.task_name if self.task_name else TaskType.RIG
        typed_data_directory = _get_typed_data_directory(
            self.asset_data_directory, task_name, data_type)
        return self.init_directory(typed_data_directory)

    def get_data_file_path(self, data_type: namedtuple):
        directory = self._get_directory(data_type.name)
        file_path = get_latest_file_path_from_directory(directory,
                                                        data_type.ext)
        return file_path

    def get_asset_structure_data_directory(self):
        return self._get_directory(ASSET_STRUCTURE_DATA_TYPE.name)

    def get_guides_matrix_data_directory(self):
        return self._get_directory(GUIDES_DATA_TYPE.name)

    def get_anim_shapes_data_directory(self):
        return self._get_directory(SHAPES_DATA_TYPE.name)

    def get_skin_data_file_directory(self) -> str:
        return self._get_directory(SKIN_DATA_TYPE.name)

    def get_asset_structure_data_file_path(self):
        return self.get_data_file_path(ASSET_STRUCTURE_DATA_TYPE.name)

    def get_guides_matrix_data_file_path(self):
        return self.get_data_file_path(GUIDES_DATA_TYPE.name)

    def get_anim_shapes_data_file_path(self):
        return self.get_data_file_path(SHAPES_DATA_TYPE.name)

    def get_skin_data_file_path(self) -> str:
        return self.get_data_file_path(SKIN_DATA_TYPE.name)
