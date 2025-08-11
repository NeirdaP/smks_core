# Standard Libraries
from functools import wraps
from typing import Any, Callable

# Core
from smks_core.src.exceptions import UserCancelledWarning
from smks_core.src.qt.dialogs.error_dialog import ErrorDialog


def show_error_dialog(func: Callable) -> Callable:
    """
    Decorator that displays an error dialog if an exception occurs during
    function execution, except for UserCancelledWarning, which is handled
    silently.

    Args:
        func: The function to wrap and execute.

    Returns:
        A callable that executes the wrapped function and handles exceptions.

    Raises:
        Any exception raised by the wrapped function, displayed in an error
        dialog, except for UserCancelledWarning.
    """
    @wraps(func)
    def inner(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except UserCancelledWarning as e:
            # Log or handle silently, since it's user-cancelled action
            print(f"User cancelled: {e}")
        except Exception as e:
            # Show an error dialog for unexpected exceptions
            error_dialog = ErrorDialog(e)
            error_dialog.exec_()
            raise

    return inner
