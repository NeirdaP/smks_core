# Standard Libraries
from typing import Iterable

# Core
from smks_core.src.headless.linguistics.english.constants import ES_PLURALS
from smks_core.src.headless.linguistics.english.enums import PluralSuffix
from smks_core.src.python.object_types import check_type
from smks_core.src.python.utils import get_length


def get_plural_suffix(singular_noun):
    """Get appropriate plural suffix from noun."""
    for suffix in ES_PLURALS:
        if singular_noun.endswith(suffix):
            return PluralSuffix.ES
    return PluralSuffix.S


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
        plural_suffix = get_plural_suffix(singular_noun)
    check_type(plural_suffix, PluralSuffix, 'plural_suffix')

    if get_length(input_value) > 1:
        return str(plural_suffix.value)
    else:
        return ''
