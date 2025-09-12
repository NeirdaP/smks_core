# Standard Libraries
from functools import cached_property
from pathlib import Path

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe
from smks_core.src.pipe.api import (retrieve_project_name_from_pipe,
                                    retrieve_asset_name_from_pipe,
                                    retrieve_task_type_from_pipe,
                                    retrieve_asset_data_directory_from_pipe)
from smks_core.src.pipe.constants import TASK_NAMES
from smks_core.src.pipe.enums import TaskType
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
    def asset_data_directory(self) -> Path:
        LOGGER.info(f'Retrieving asset_data_directory from the pipe...')
        return retrieve_asset_data_directory_from_pipe()

    @property
    def task_index(self) -> int:
        try:
            task_type = self.task_type
            for i, task_name in enumerate(TASK_NAMES):
                if task_name == task_type:
                    LOGGER.info(f'returning i as task_index: {i}')
                    return i
        except NoPipeTaskError as e:
            LOGGER.warning(str(e))
        raise NoPipeTaskIndexError(f'No task index could be found from pipe.')
