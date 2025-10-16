from smks_core.src.headless.linguistics.english.morphology.plural import plural
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER


def get_label(input_list: list, list_name: str):
    # tweak to avoid having several plurals
    if list_name.endswith('s'):
        return list_name
    else:
        return f'{list_name}{plural(input_list)}'


def print_list(input_list: list, list_name: str, indent: int=0):
    """
    print a list using LOGGER.info and indents for clarity
    """
    label = get_label(input_list, list_name)
    LOGGER.info(f'{get_(indent)}- {len(input_list)} {label}:')
    for item in input_list:
        LOGGER.info(f'{get_(indent + 1)}- {item}')
