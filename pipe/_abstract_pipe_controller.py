from abc import ABC, abstractmethod

from smks_core.pipe.path_tools import prepare_directory


class AbstractPipeController(ABC):
    """
    Abstract base class for a generic pipe controller with basic task and
    project functionalities.
    """
    @staticmethod
    def init_directory(directory_path) -> str:
        if directory_path is None:
            raise RuntimeError('No path selected.')
        prepare_directory(directory_path)
        return directory_path

    @property
    @abstractmethod
    def current_task(self) -> object:
        """Get the current task."""
        ...

    @property
    @abstractmethod
    def project(self) -> object:
        """Get the current project."""
        ...

    @property
    @abstractmethod
    def project_name(self) -> str:
        """Get the name of the current project."""
        ...

    @property
    @abstractmethod
    def asset(self) -> object:
        """Get the current asset."""
        ...

    @property
    @abstractmethod
    def asset_name(self) -> str:
        """Get the name of the current asset."""
        ...

    @classmethod
    @abstractmethod
    def get_asset_structure_default_directory(cls) -> str:
        """Get the default directory for asset structure save/load actions."""
        ...

    @classmethod
    @abstractmethod
    def get_guides_matrix_default_directory(cls) -> str:
        """Get the default directory for guide matrices save/load actions."""
        ...

    @classmethod
    @abstractmethod
    def get_anim_shapes_data_directory(cls) -> str:
        """Get the default directory for animation shapes save/load actions."""
        ...

    @classmethod
    @abstractmethod
    def get_skin_data_directory(cls) -> str:
        """Get the default directory for skin weights save/load actions."""
        ...
