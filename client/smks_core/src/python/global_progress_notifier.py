# Standard Libraries
from typing import Callable, Set, FrozenSet, TypeVar, Generic, Iterator

# Handlers take no arguments and return nothing
T = TypeVar("T", bound=Callable[[], None])


class GlobalProgressNotifier(Generic[T]):
    """
    A Singleton class that manages and executes a set of handler functions
    for progress updates across the application.

    This class ensures that only one instance exists, and it provides methods
    to register, remove, and trigger progress handlers. It is used for
    event-driven programming, notifications, or tracking progress updates.

    Attributes:
        _handlers (set[callable]): A set of callable handler functions.
    """
    _instance = None  # Class-level reference for the singleton instance

    def __new__(cls, *args, **kwargs):
        """Ensure only one instance of ProgressNotifier is created."""
        if not cls._instance:
            cls._instance = super().__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        """Initialize the handlers set only if it’s not already initialized."""
        if not hasattr(self, "_handlers"):
            self._handlers: Set[T] = set()

    # region Properties
    @property
    def handlers(self) -> FrozenSet[Callable[[], None]]:
        """
        Get a frozen set of registered handlers to prevent external
        modification.

        Returns:
            frozenset[callable]: A frozen set of handlers.
        """
        return frozenset(self._handlers)
    # endregion

    # region Public Methods
    def add_handler(self, handler: T) -> None:
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler (callable): The handler to be added.

        Raises:
            TypeError: If `handler` is not callable.
        """
        if not callable(handler):
            raise TypeError(
                f"Handler must be callable, got {type(handler).__name__}")
        self._handlers.add(handler)

    def remove_handler(self, handler: T) -> None:
        """
        Remove a handler from the list of handlers.

        Args:
            handler (callable): The handler to be removed.

        Raises:
            ValueError: If the handler is not found in the set.
        """
        if handler not in self._handlers:
            raise ValueError("Handler not found; cannot remove.")
        self._handlers.remove(handler)

    def remove_handler_silently(self, handler: T) -> None:
        """Remove a handler if it exists, otherwise do nothing."""
        self._handlers.discard(handler)  # No error if handler isn’t found

    def add_handlers(self, handlers: Set[T]) -> None:
        """
        Add multiple handlers at once.

        Args:
            handlers (set[callable]): A set of callable handlers.

        Raises:
            TypeError: If any handler is not callable.
        """
        if not all(callable(h) for h in handlers):
            raise TypeError("All handlers must be callable")
        self._handlers.update(handlers)

    def run_progress_handlers(self) -> None:
        """Execute all registered handlers."""
        list(map(lambda handler: handler(), self._handlers))
    # endregion

    # region Dunder Methods
    def __iter__(self) -> Iterator[T]:
        """Allows iteration over handlers directly."""
        return iter(self._handlers)

    def __len__(self) -> int:
        """Return the number of registered handlers."""
        return len(self._handlers)

    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<ProgressNotifier handlers={len(self._handlers)}>"
    # endregion
