from smks_core.src.smks_utils.linguistics.english.tools import get_label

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
