# Standard Libraries
import math


# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.lists import (
    check_lists_are_the_same_length)

# Core - Utils - Maths
from .scalars.utils import is_close


def compare_list_values(list_a, list_b, tolerance=0.0001):
    LOGGER.debug('Comparing 2 lists...')
    check_lists_are_the_same_length(list_a, list_b)
    values_are_close = []
    for a, b in zip(list_a, list_b):
        LOGGER.debug(f'{a}, {b}')
        values_are_close.append(is_close(a, b, abs_tol=tolerance))
    return values_are_close


def compare_list_signs(list_a, list_b, tolerance=0.0001):
    check_lists_are_the_same_length(list_a, list_b)
    signs_are_identical = []
    sign_list_a = [math.copysign(1, a) for a in list_a]
    sign_list_b = [math.copysign(1, b) for b in list_b]
    for a, b in zip(sign_list_a, sign_list_b):
        signs_are_identical.append(a == b)
    return signs_are_identical


def similar_float_lists(list_a, list_b, tolerance=0.0001):
    similar_lists = True
    for a, b in zip(list_a, list_b):
        result = is_close(a, b, abs_tol=tolerance)
        if not result:
            similar_lists = False
    return similar_lists


def get_signed_value(source_value) -> list:
    """
    Args:
        source_value:

    Returns:
        given value multiplied by -1
    """
    return [-1 * a for a in source_value]
