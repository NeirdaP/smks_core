from smks_core.logging import LOGGER

from smks_core.pipe import kabaret_tools as kbt
from smks_core.pipe.path_tools import (prepare_directory,
                                       get_task_asset_structure_file_path, )
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning


class PipeController(object):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    def __init__(self):
        super().__init__()

    @staticmethod
    def get_kabaret_asset_name():
        """
        Get asset name from current Maya Kabaret Scene
        """
        try:
            current_task = kbt.get_current_task()
            LOGGER.debug('current_task: {}'.format(current_task))
            asset_instance = kbt.get_asset_from_task(current_task)
            LOGGER.debug('asset_instance: {}'.format(asset_instance))
            asset_name = kbt.get_asset_name(asset_instance)
            LOGGER.debug('asset_name: {}'.format(asset_name))
            return asset_name
        except AttributeError as e:
            LOGGER.warning('Unable to get asset name because: {}'.format(e))
            LOGGER.warning('Returning empty string.')
            return ''

    @staticmethod
    def get_asset_structure_default_directory():
        default_path = get_task_asset_structure_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return default_path
