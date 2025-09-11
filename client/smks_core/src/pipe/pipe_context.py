# Standard Libraries
from functools import cached_property
from pathlib import Path

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe - Api
from smks_core.src.pipe.api import (retrieve_project_name_from_pipe,
                                    retrieve_asset_name_from_pipe,
                                    retrieve_task_type_from_pipe,
                                    retrieve_asset_data_directory_from_pipe)

# Core - Pipe - Enums
from smks_core.src.pipe.enums import TaskType




class PipeContext:
    """
    Provides cached access to project, asset, and task metadata
    retrieved from the pipeline source.

    Attributes are loaded lazily on first access and then cached
    to avoid repeated queries to the pipeline.
    """
    def __init__(self):
        self._project_name = None
        self._asset_name = None
        self._task_type = None
        self._asset_data_directory = None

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
