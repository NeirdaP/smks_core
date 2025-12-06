from smks_core.src.smks_utils.linguistics import plural

# Local Relative imports
from .utils import get_
from .singletons import LOGGER


def print_list(input_list: list, list_name: str, indent: int=0):
    """
    print a list using LOGGER.info and indents for clarity
    """
    label = get_label(input_list, list_name)
    LOGGER.info(f'{get_(indent)}- {len(input_list)} {label}:')
    for item in input_list:
        LOGGER.info(f'{get_(indent + 1)}- {item}')


def get_label(input_list: list, list_name: str):
    # tweak to avoid having several plurals
    if list_name.endswith('s'):
        return list_name
    else:
        return f'{list_name}{plural(input_list)}'
