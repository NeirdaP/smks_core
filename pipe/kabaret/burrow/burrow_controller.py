from smks_core.pipe._abstract_pipe_controller import (
    AbstractPipeController)
from smks_core.pipe.kabaret.burrow.assets import get_asset_name

from smks_core.pipe.kabaret.burrow.projects import (get_project_from_task,
                                                    get_project_name, )
from smks_core.pipe.kabaret.burrow.tasks import (get_current_task,
                                                 get_asset_from_task,
                                                 get_task_name, )
from smks_core.pipe.directories import (get_skin_data_directory,
                                        get_task_guides_file_path,
                                        get_task_shapes_file_path,
                                        get_task_asset_structure_file_path,
                                        get_asset_data_directory, )
from smks_core.pipe.path_tools import DataTypes


class BurrowController(AbstractPipeController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """

    def get_skin_data_directory(self) -> str:
        asset_data_directory = get_asset_data_directory()
        path = get_skin_data_directory(asset_data_directory, self.task_name,
                                       DataTypes.SKIN)
        return self.init_directory(path)

    def get_asset_structure_default_directory(self):
        asset_data_directory = get_asset_data_directory()
        path = get_task_asset_structure_file_path(asset_data_directory,
                                                  self.task_name,
                                                  DataTypes.ASSET_STRUCTURE)
        return self.init_directory(path)

    @classmethod
    def get_guides_matrix_default_directory(cls):
        return cls.init_directory(get_task_guides_file_path())

    @classmethod
    def get_anim_shapes_data_directory(cls):
        return cls.init_directory(get_task_shapes_file_path())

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
        return get_project_name(self.project)

    @property
    def asset_name(self):
        """
        Get asset name from current Maya Kabaret Scene
        """
        return get_asset_name(self.asset)

    @property
    def task_name(self):
        return get_task_name(self.current_task)
