from smks_core.logging import LOGGER

from smks_core.pipe.kabaret_tools import (get_current_task,
                                          get_asset_from_task, get_asset_name,
                                          get_project_from_task,
                                          get_project_name, )
from smks_core.pipe.path_tools import (prepare_directory,
                                       get_task_asset_structure_file_path,
                                       get_task_guides_file_path,
                                       get_task_shapes_file_path, )
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning


class PipeController(object):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    def __init__(self):
        super().__init__()

    @property
    def current_task(self):
        """
        Returns (Kabaret Task):
        """
        return get_current_task()

    @property
    def project(self):
        return get_project_from_task(self.current_task)

    @property
    def project_name(self):
        return get_project_name(self.project)

    @property
    def asset(self):
        """
        Returns (Kabaret Asset): Kabaret asset from current task
        """
        return get_asset_from_task(self.current_task)

    @property
    def asset_name(self):
        """
        Get asset name from current Maya Kabaret Scene
        """
        try:
            return get_asset_name(self.asset)
        except AttributeError as e:
            LOGGER.warning(f'Unable to get asset name because: {e}')
            LOGGER.warning('Returning empty string.')
            return ''

    @staticmethod
    def init_directory(directory_path):
        if directory_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'directory_path: {directory_path}')
        prepare_directory(directory_path)
        return directory_path


    @classmethod
    def get_asset_structure_default_directory(cls):
        return cls.init_directory(get_task_asset_structure_file_path())

    @classmethod
    def get_guides_matrix_default_directory(cls):
        return cls.init_directory(get_task_guides_file_path())

    @classmethod
    def get_anim_shapes_default_directory(cls):
        return cls.init_directory(get_task_shapes_file_path())
