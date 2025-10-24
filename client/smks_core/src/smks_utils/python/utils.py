# Standard libraries
from typing import Union, Iterable


def get_length(input_value: Union[int, Iterable]) -> int:
    """
    Args:
        input_value: input value that could either be an iterable or an int.

    Returns:
        An int corresponding to the length of input_value if it is an
        iterable, or the input_value itself if it is an int.
    """
    if isinstance(input_value, (list, tuple, set)):
        return len(input_value)
    elif type(input_value) is int:
        return input_value
    else:
        raise TypeError(f'Expected an input_value of type: '
                        f'{list, tuple, set, int}, got: {type(input_value)}.')
