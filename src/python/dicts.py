from collections import OrderedDict
from typing import Any, Union

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.object_types import check_type


def print_dict(input_dict: dict, label: str, separator: str=':'):
    """
    Use LOGGER constant to print key, value in a vertical way separated by
    separator.
    Args:
        input_dict:
        label: label
        separator: default is ':'

    """
    if input_dict is None:
        LOGGER.info(f'{label}: {None}')
        return

    LOGGER.info(f'{label}:')
    _ = ' ' * 4
    for key, value in input_dict.items():
        LOGGER.info(f'{_}{key}{_}{separator}{_}{value}')


def print_dict_unfold(input_dict: dict):
    for key, value in input_dict.items():
        LOGGER.info(f'{key} ({len(value)}):')
        for item in value:
            LOGGER.info(f'\t{item}')


def get_missing_keys(dict_a, dict_b):
    missing_keys = []
    for key, a_value in dict_a.items():
        if key not in dict_b:
            missing_keys.append(key)
    return missing_keys


def get_different_values(dict_a, dict_b):
    different_values = {}
    for key, a_value in dict_a.items():
        b_value = dict_b.get(key)
        if a_value != b_value:

            different_values[key] = (a_value, b_value)
    return different_values


def dict_depth(input_dict: dict, key: str):
    """
    Return the depth of a nested input dict, based on a specific key.
    Args:
        input_dict: dict to get depth from
        key: specify the key that should be used to walk through the (str)
    entire dict to determine its depth.

    Returns:
        Depth of the dict
    """
    if isinstance(input_dict, dict):
        if key in input_dict:
            children_dict = input_dict
        else:
            _sub_dict = next(iter(input_dict.values()), {})
            children_dict = _sub_dict
        results = []
        for child in children_dict.get(key):
            result = dict_depth(child, key)
            LOGGER.info(f'result: {result}')
            results.append(result)
        max_results = 0
        if results:
            max_results = max(results)
        return 1 + max_results
    return 0


def count_key_occurrences(data: Union[dict, list], target_key):
    """
    Args:
        data:
        target_key:

    Returns:
        Amount of occurrences of a target key, within given dict or list.
    """
    count = 0
    if isinstance(data, dict):
        if target_key in data:
            count += 1
        for value in data.values():
            count += count_key_occurrences(value, target_key)
    elif isinstance(data, list):
        for item in data:
            count += count_key_occurrences(item, target_key)
    return count


def compare_dicts(dict_a, dict_b):
    """
    Compare given dicts and return the amount of differences.
    """
    differences = []

    if not dict_a:
        differences.append('dict_a is empty.')

    if not dict_b:
        differences.append('dict_b is empty.')

    if differences:
        return differences

    length_a = len(dict_a)
    length_b = len(dict_b)
    if length_a != length_b:
        differences.append(
            'len(dict_a) != len(dict_b) ({} - {})'.format(length_a, length_b))

    b_missing_keys = get_missing_keys(dict_a, dict_b)
    a_missing_keys = get_missing_keys(dict_b, dict_a)

    a_differences = get_different_values(dict_a, dict_b)

    if a_differences:
        for key, (a_value, b_value) in a_differences.items():
            differences.append('{}: {} (a) != (b) {}'.format(
                key, a_value, b_value))

    b_differences = get_different_values(dict_b, dict_a)
    if b_differences:
        for key, (b_value, a_value) in b_differences.items():
            if key not in list(a_differences.keys()):
                differences.append('{}: {} (b) != (a) {}'.format(
                    key, b_value, a_value))

    if b_missing_keys:
        differences.append(
            'dict_b has {} missing key{} from dict_a {}'.format(
                len(b_missing_keys),
                's' * (len(b_missing_keys) > 1),
                b_missing_keys
            )
        )

    if a_missing_keys:
        differences.append(
            'dict_a has {} missing key{} from dict_b {}'.format(
                len(a_missing_keys),
                's' * (len(a_missing_keys) > 1),
                a_missing_keys
            )
        )

    if differences:
        LOGGER.debug('Found {} differences:'.format(len(differences)))
        for difference in differences:
            LOGGER.debug('{}- {}'.format(SPACE, difference))
    return differences


def print_differences(differences, indent=0):
    if differences:
        LOGGER.info('{}Found {} difference{}:'.format(
            SPACE * indent, len(differences), 's' * (len(differences) > 1)))
        for difference in differences:
            LOGGER.info('{}- {}'.format(SPACE * (indent + 1), difference))


def get_dict_key_from_value(input_dict: dict, value: Any) -> Any:
    """
    Get the key from a dictionary given the value.
    Args:
        input_dict (dict): The dictionary to search.
        value (object): The value to search for.

    Returns:
        str: The key of the value in the dictionary.

    Raises:
        ValueError: If the value is not found in the dictionary.

    Example:
        input_dict = {"key1": 1, "key2": 2, "key3": 3}
        value = 2
        get_dict_key_from_value(input_dict, value)
        "key2"
    """
    return next(key for key, val in input_dict.items() if val == value)


def get_filtered_dict(input_dict, keys_to_keep=None):
    """Return a smaller dict including exclusively given list_of_keys"""
    check_type(input_dict, (dict, OrderedDict), 'input_dict')
    if isinstance(input_dict, OrderedDict):
        return OrderedDict((k, input_dict[k]) for k in keys_to_keep
                           if k in input_dict)
    elif isinstance(input_dict, dict):
        return {k: input_dict[k] for k in keys_to_keep if k in input_dict}
    else:
        raise TypeError(f'Expected an input dict of type dict or '
                        f'OrderedDict, got: {type(input_dict)}')
