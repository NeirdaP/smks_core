# Standard Libraries
import inspect
from types import ModuleType


def get_functions_from_an_imported_module(imported_module: ModuleType) -> list:
    """
    Get a list of all functions defined within the given imported_module
    Args:
        imported_module: instance of an imported module

    Returns:
        list of functions available in the given module
    """
    # Filter out functions using inspect.isfunction
    functions_list = [_ for _ in dir(imported_module)
                      if inspect.isfunction(getattr(imported_module, _))]
    return functions_list
