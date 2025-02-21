from typing import Callable, Set, FrozenSet


class ProgressNotifier:
    """
    A controller that manages and executes a set of handler functions.

    This class allows adding, removing, and executing handler functions,
    which can be used for event-driven programming, notifications, or
    tracking progress updates.

    Attributes:
        _handlers (set[callable]): A set of callable handler functions.
    """

    def __init__(self):
        self._handlers: Set[Callable] = set()

    # region Properties
    @property
    def handlers(self) -> FrozenSet[Callable]:
        """
        Get a frozen set of registered handlers to prevent external
        modification.

        Returns:
            frozenset[callable]: A frozen set of handlers.
        """
        return frozenset(self._handlers)
    # endregion

    # region Public Methods
    def add_handler(self, handler: Callable) -> None:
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

    def remove_handler(self, handler: callable) -> None:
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

    def add_handlers(self, handlers: Set[Callable]) -> None:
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
        """
        Run every declared handler method (without any arguments).
        This is used to notify progress of a given task.
        """
        for handler in self._handlers:
            handler()
    # endregion
