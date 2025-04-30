import re

from smks_core.src.logging import LOGGER


def get_float_iterable(input_string) -> list:
    """
    Return a float list from given input_string
    Args:
        input_string:

    Returns:
        list containing floats
    """
    iterables = {'()': tuple, '[]': list}
    _type = None
    for couple in list(iterables.keys()):
        _type = iterables.get(couple)
        start, end = couple
        start_is_valid = input_string.startswith(start)
        end_is_valid = input_string.endswith(end)

        if start_is_valid :
            if not end_is_valid:
                raise RuntimeError(f'input_string {input_string} starts like '
                                   f'a {_type} with a \'{start}\' but does '
                                   f'not end with a: \'{end}\'.')
            content = input_string[1:-1].split(',')

            float_iterable = []
            for value in content:
                float_iterable.append(float(value))

            return float_iterable if _type is list else tuple(float_iterable)

    raise RuntimeError(f'Unable to get a float iterable from input_string '
                       f'{input_string} and _type {_type}')


def get_digit_sequences_from_string(input_string: str) -> list:
    """
    The re.findall method is used to find all sequences of digits in the
    string. It returns a list of all matches.
    \d+ is used in the regex pattern to match one or more digits.
    The + quantifier means "one or more".
    Args:
        input_string:

    Returns:
        list of all consecutive digit sequences.

    """
    return re.findall(r'\d+', input_string)


def get_camel_from_lower_snake(lower_snake_case_text: str):
    category_name_parts = lower_snake_case_text.split('_')
    capitalized_parts = [part.capitalize() for part in category_name_parts]
    camel_case_text = ''.join(capitalized_parts)
    LOGGER.info(f'camel_case_text: {camel_case_text}')
    return camel_case_text


def remove_leading_underscore(text: str):
    """
    Returns given text without the first character, if it is an underscore '_'
    """
    if text[0] == '_':
        return text[1:]
    else:
        return text


def get_nice_name_from_lower_snake_case(input_str: str):
    """Split given string on underscores and return a nice name using spaces"""
    return ' '.join([n.capitalize() for n in input_str.split('_')])
