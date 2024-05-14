from smks_core.logging import LOGGER


def print_dict(input_dict: dict, label: str, separator: str=':'):
    """
    Use LOGGER constant to print key, value in a vertical way separated by
    separator.
    Args:
        input_dict:
        label: label
        separator: default is ':'

    """
    LOGGER.info(f'{label}:')
    _ = ' ' * 4
    for key, value in input_dict.items():
        LOGGER.info(f'{_}{key}{_}{separator}{_}{value}')
