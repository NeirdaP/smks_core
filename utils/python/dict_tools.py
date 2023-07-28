"""dict tools module"""
from smks_core.logging import LOGGER, SPACE
import ast


def string_as_dict(string_input):
    LOGGER.debug('string_input: {} ({})'.format(
        string_input, type(string_input)))
    if not isinstance(string_input, str):
        raise TypeError(
            'Expected an inputstring os type basestring, got {}'.format(
                type(string_input)))
    if string_input == '':
        raise ValueError('String input should not be empty')
    if not string_input.startswith('{') and not string_input.endswith('}'):
        raise ValueError(
            'Expected a string_input starting with {{ and ending with }}, '
            'got \'{}\''.format(string_input))
    clean_string = string_input.replace('null', 'None')
    LOGGER.debug('clean_string: {} ({})'.format(
        clean_string, type(clean_string)))
    try:
        return ast.literal_eval(clean_string)
    except Exception as e:
        LOGGER.error(e)
        raise


def dict_as_string(dict_input):
    return str(dict_input)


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


def compare_dicts(dict_a, dict_b):
    """
    Compare given dicts and return the amount of differences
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


def get_dict_key_from_value(input_dict, value):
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
    # # not optimized
    # return list(input_dict.keys())[list(input_dict.values()).index(value)]
    # optimized
    return next(key for key, val in input_dict.items() if val == value)

