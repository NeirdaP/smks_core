import ast
from typing import Any, Type

from smks_core.logging import LOGGER


def get_ast_valid_string(input_string: str) -> str:
    """
    Replace 'null' with 'None', 'true' with 'True', and 'false' with 'False' in
    the input string.
    Args:
        input_string: string to modify.

    Returns:
        output_string with replacements applied.
    """
    replacements = {'null': 'None', 'true': 'True', 'false': 'False'}
    output_string = input_string
    for old, new in replacements.items():
        output_string = output_string.replace(old, new)
    return output_string


def serialize_dict(input_dict: dict) -> str:
    """
    :param input_dict: python dict to convert into a string (unicode)
    :return: unicode representation of given input_dict
    :rtype: unicode
    """
    return str(input_dict)


def _check_input_string(input_string: str, valid_starts: str=None,
                        valid_ends: str= None):
    """
    Check if input_strings matches the type, value and format expectations.
    Args:
        input_string: string to check before deserializing it.
        valid_starts: valid characters for input_string's first character.
        valid_ends: valid characters for input_string's last character.

    Raises:
        TypeError: if input_string is not of type str
        ValueError: if input_string is empty
        AssertionError: if first character is not in the valid_starts string.
        AssertionError: if last character is not in the valid_ends string.

    """
    if not isinstance(input_string, str):
        raise TypeError(f'Expected an input string of type str, got: '
                        f'{type(input_string)}.')
    if not input_string:
        raise ValueError(f'Expected a non empty string input, got: '
                         f'{input_string}')

    valid_start = any([input_string.startswith(_) for _ in valid_starts])
    assert valid_start, (f'Expected a string_input starting with '
                         f'{valid_starts}, got: {input_string}.')
    valid_end = any([input_string.endswith(_) for _ in valid_ends])
    assert valid_end, (f'Expected a string_input ending with {valid_ends}, '
                       f'got: {input_string}.')


def deserialize_string(input_string, expected_type: Type=None, valid_starts=None,
                       valid_ends=None) -> Any:
    """
    Deserialize given input_string into the expected type provided, assuming
    the string starts with any of the valid_starts characters and ends with
    any of the valid_ends characters.
    Args:
        input_string:
        expected_type:
        valid_starts: valid characters for input_string's first character.
        valid_ends: valid characters for input_string's last character.

    Returns:
        An instance of expected_type
    """
    _check_input_string(input_string, valid_starts, valid_ends)

    valid_string = get_ast_valid_string(input_string)
    try:
        return ast.literal_eval(valid_string)
    except Exception as e:
        LOGGER.error(f'Could not deserialize input_string:\n{input_string}\n'
                     f'into {expected_type}, because: {e}')
        raise e


def deserialize_dict(input_string: str) -> dict:
    """
    Deserialize given input string into a python dict
    Args:
        input_string: str that should be converted into a dict.

    Returns:
        deserialized dict.
    """
    return deserialize_string(input_string, dict, valid_starts='{',
                              valid_ends='}')


def deserialize_list(input_string: str) -> list:
    """
    Deserialize given input string into a python list
    Args:
        input_string: 

    Returns:
        deserialized list
    """
    return deserialize_string(input_string, dict, valid_starts='[(',
                              valid_ends=')]')
