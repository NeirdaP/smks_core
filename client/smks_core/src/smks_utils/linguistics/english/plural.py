from __future__ import annotations

# Standard Libraries
from collections.abc import Iterable

# Local Relative Imports
from .constants import ES_PLURALS
from .enums import PluralSuffix


def plural(input_value: Iterable, singular_noun: str=None) -> str:
    """
    Args:
        input_value: input value that could either be an iterable or an int.
        singular_noun: singular form of a noun to get plural for.

    Returns:
        's' only if the input_value has a two or more length
    """
    plural_suffix = PluralSuffix.S
    if singular_noun is not None:
        plural_suffix = _get_plural_suffix(singular_noun)

    if not isinstance(plural_suffix, PluralSuffix):
        raise TypeError('Expected plural_suffix of type PluralSuffix, '
                        f'got: {plural_suffix=} of type: '
                        f'{type(plural_suffix)}.')

    if get_length(input_value) > 1:
        return str(plural_suffix.value)
    else:
        return ''


def _get_plural_suffix(singular_noun: str | list[str] | tuple[str, ...]):
    """Get appropriate plural suffix from noun."""
    for suffix in ES_PLURALS:
        if isinstance(singular_noun, str) and singular_noun.endswith(suffix):
            return PluralSuffix.ES
        elif isinstance(singular_noun, (tuple, list)):
            matches = [_.endswith(suffix) for _ in singular_noun]
            if all(matches):
                return PluralSuffix.ES
    return PluralSuffix.S


def get_length(input_value: int | Iterable) -> int:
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
