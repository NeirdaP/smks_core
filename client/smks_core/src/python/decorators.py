# Standard Libraries
import functools
from typing import Callable


def try_report(func: Callable) -> Callable:
    """
    Decorator that catches any exception and adds it to a Report instance if
    provided.
    Args:
        func: The function to be decorated.

    Returns: The decorated function.
    """
    @functools.wraps(func)
    def inner(*args, **kwargs):
        self = args[0]
        try:
            result = func(*args, **kwargs)
            if self.report is not None:
                self.report.add_success(result)
            return result
        except Exception as e:
            if self.report is not None:
                self.report.add_exception(e)
            raise e
    return inner
