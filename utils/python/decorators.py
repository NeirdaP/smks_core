import time
from functools import wraps


# def perf_counter(func):
#     # Record the starting time
#     start_time = time.perf_counter()
#
#     # Call your function
#     result = func()
#
#     # Record the ending time
#     end_time = time.perf_counter()
#
#     # Calculate the elapsed time
#     elapsed_time = end_time - start_time
#
#     print(f"Elapsed time: {elapsed_time:.4f} seconds")
#     return result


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
