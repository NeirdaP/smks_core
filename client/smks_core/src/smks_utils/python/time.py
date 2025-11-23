# Standard libraries
import time
from datetime import datetime
from functools import wraps


def get_timestamp():
    """return current time as a timestamp yyyymmddhhmmss."""
    # datetime object containing current date and time
    now = datetime.now()
    print(("now =", now))
    # dd/mm/YY H:M:S
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    print(("date and time: ".format(timestamp)))
    return timestamp


def measure_elapsed_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Record the starting time
        start_time = time.perf_counter()

        # Call the original function with its arguments and keyword arguments
        result = func(*args, **kwargs)

        # Record the ending time
        end_time = time.perf_counter()

        # Calculate the elapsed time
        elapsed_time = end_time - start_time

        print(f"Elapsed time for {func.__name__}: {elapsed_time:.4f} seconds")
        return result

    return wrapper


def get_time_suffix(start_time: time) -> str:
    elapsed_time = time.time() - start_time  # Calculate elapsed time
    return f' {elapsed_time:.2f} seconds.'
