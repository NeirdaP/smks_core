import ast

from smks_core.logging import LOGGER
from smks_core.python.json_tools import get_ast_valid_string


def serialize_dict(input_dict: dict) -> str:
    """
    :param input_dict: python dict to convert into a string (unicode)
    :return: unicode representation of given input_dict
    :rtype: unicode
    """
    return str(input_dict)


def deserialize_dict(input_string: str) -> dict:
    """
    Deserialize given input string into a python dict
    Args:
        input_string: str that should be converted into a dict.

    Returns:
        deserialized dict.
    """
    if not isinstance(input_string, str):
        raise TypeError(f'Expected an input string os type str, got: '
                        f'{type(input_string)}.')
    if input_string == '':
        raise ValueError('String input should not be empty')
    if not all((input_string.startswith('{'), input_string.endswith('}'))):
        raise ValueError(f'Expected a string_input starting with {{ and '
                         f'ending with }}, got \'{input_string}\'.')
    valid_string = get_ast_valid_string(input_string)
    try:
        return ast.literal_eval(valid_string)
    except Exception as e:
        LOGGER.error(e)
        raise e
