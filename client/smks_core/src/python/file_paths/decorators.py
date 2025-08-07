import os


def normpath(func):
    """
    Decorator that normalizes str paths.
    Args:
        func:

    Returns:

    """
    def wrapper(*args, **kwargs):
        path = func(*args, **kwargs)
        normalized_path = os.path.normpath(path)
        return normalized_path
    return wrapper
