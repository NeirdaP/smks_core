# Standard Libraries
from functools import cached_property
from pathlib import Path

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.api import (retrieve_project_name_from_pipe,
                                    retrieve_asset_name_from_pipe,
                                    retrieve_task_type_from_pipe,
                                    resolve_pipe_directory,
                                    retrieve_root_data_directory_from_pipe)
from smks_core.src.pipe.constants import (TASK_NAMES)
from smks_core.src.pipe.enums import TaskType, DataType
from smks_core.src.pipe.exceptions import NoPipeTaskError, NoPipeTaskIndexError


class PipeContext:
    """
    Provides cached access to project, asset, and task metadata
    retrieved from the pipeline source.

    Attributes are loaded lazily on first access and then cached
    to avoid repeated queries to the pipeline.
    """
    @cached_property
    def project_name(self):
        LOGGER.info(f'Retrieving project_name from the pipe...')
        return retrieve_project_name_from_pipe()

    @cached_property
    def asset_name(self) -> str:
        """
        Returns:
            Any asset name that can be found from the pipe solution (
            Ayon, Kabaret, etc...), if any.
        """
        LOGGER.info(f'Retrieving asset_name from the pipe...')
        return retrieve_asset_name_from_pipe()

    @cached_property
    def task_type(self) -> TaskType:
        """
        Returns:
            TaskType instance
        """
        LOGGER.info(f'Retrieving task_type from the pipe...')
        return retrieve_task_type_from_pipe()

    @cached_property
    def root_data_directory(self) -> Path:
        return retrieve_root_data_directory_from_pipe()

    @cached_property
    def asset_data_directory(self) -> Path:
        return resolve_pipe_directory(self.root_data_directory,
                                      DataType.PYMONK_DATA_DIR)

    @cached_property
    def skinning_data_directory(self) -> Path:
        return resolve_pipe_directory(self.root_data_directory,
                                      DataType.SKINNING_DATA_DIR)

    @property
    def asset_structure_data_directory(self) -> Path:
        return self._get_pipe_directory(DataType.ASSET_STRUCTURE)

    @property
    def guides_matrix_data_directory(self) -> Path:
        return self._get_pipe_directory(DataType.GUIDES)

    @property
    def guide_joints_shape_data_directory(self) -> Path:
        return self._get_pipe_directory(DataType.GUIDE_JOINTS_SHAPE)

    @cached_property
    def anim_shape_data_directory(self) -> Path:
        return self._get_pipe_directory(DataType.ANIMS_SHAPE)

    @property
    def task_index(self) -> int:
        LOGGER.info(f'Trying to solving task_index...')
        try:
            task_type = self.task_type
            if task_type is None:
                return 0
            LOGGER.info(f'Solving task_index from task_type: {task_type}...')
            for i, task_name in enumerate(TASK_NAMES):
                if task_name == task_type.value:
                    LOGGER.info(f'returning i as task_index: {i}')
                    return i
        except NoPipeTaskError as e:
            LOGGER.warning(str(e))
        raise NoPipeTaskIndexError(f'No task index could be found from pipe.')

    # region Private Methods
    def _get_pipe_directory(self, data_type: DataType) -> Path:
        return resolve_pipe_directory(self.asset_data_directory, data_type)
    # endregion
