from typing import TypeVar, Callable, Any


# Type variable for methods (bound to callable with any arguments and return)
T = TypeVar('T', bound=Callable[..., Any])


def add_progress_handlers(method: T) -> T:
    """
    Decorator that runs self.root.progress.add_handlers' method prior to given
    method execution in order to propagate the handlers correctly and allow the
    progress bar to behave as expected.
    Args:
        method:

    Returns:

    """
    def wrapper(self, *args, **kwargs):
        # Add handlers before executing the method
        self.root.progress.add_handlers(self.root.progress.handlers)
        return method(self, *args, **kwargs)
    return wrapper
