from abc import ABC, abstractmethod


class AbstractPipeController(ABC):
    """
    Abstract base class for a generic pipe controller with basic task and
    project functionalities.
    """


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

