import time
from functools import wraps

from smks_core.src.logging import LOGGER
from smks_core.src.python.functions import get_message_from_function
from supa.lib.py_tools.features.pymonk.controllers._decorators import \
    get_time_suffix


def log_build(func):
    """
    Decorator that logs start time, success status, and elapsed time for a
    method.
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        # Log start message
        message = get_message_from_function(func)
        LOGGER.info(message)

        # Record the start time
        start_time = time.time()

        # Execute the function
        result = func(self, *args, **kwargs)

        # Log end message
        LOGGER.info(f'{message.success} in {get_time_suffix(start_time)}')
        return result
    return wrapper
