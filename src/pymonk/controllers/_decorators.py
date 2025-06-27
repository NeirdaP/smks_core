import time
from functools import wraps

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.functions import get_message_from_function


def update_asset_display(func):
    """Decorator that allows user notification for any raise exception.
    :rtype: object
    """
    def inner(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        try:
            self._update_current_asset_display()
        except Exception as e:
            LOGGER.error(str(e))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def progress_step(message):
    def _progress_step(func):
        def wrapper(self, *args, **kwargs):
            self.job.start_progress(asset, depth)
            result = func(self, *args, **kwargs)
            self.job.end_progress(message)
            return result
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper
    progress_step.__name__ = _progress_step.__name__
    progress_step.__doc__ = _progress_step.__doc__
    return _progress_step


def log_exception(func):
    """
    Decorator that logs any exception that occurs during the execution of the
    wrapped function.

    Args:
        func: The function to wrap and execute.

    Returns:
        A callable that executes the wrapped function and logs any exception
        raised.
    """

    @wraps(func)
    def inner(self, *args, **kwargs):
        try:
            return func(self, *args, **kwargs)
        except Exception as e:
            # Log the exception using the class's log property
            self.logger.error(f'{e}', exc_info=False)
            raise  # Re-raise the exception after logging it

    return inner


def get_time_suffix(start_time: time) -> str:
    elapsed_time = time.time() - start_time  # Calculate elapsed time
    return f' {elapsed_time:.2f} seconds.'


def log_time_and_status(func):
    """
    Decorator that logs start time, success status, and elapsed time for a
    method.
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        # Log start message
        message = get_message_from_function(func)

        self._view.show_progress_dialog()
        self._logger.debug(message.start)

        # Record the start time
        start_time = time.time()

        try:
            # Execute the function
            result = func(self, *args, **kwargs)
            self._logger.info(f'{message.success} in '
                          f'{get_time_suffix(start_time)}')
            return result
        except Exception as e:
            self._logger.error(f'{message.fail} after '
                           f'{get_time_suffix(start_time)}')
            raise e  # Re-raise the exception
    return wrapper
