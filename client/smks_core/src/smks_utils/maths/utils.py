# Standard Libraries
import math


# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.lists import (
    check_lists_are_the_same_length)
from .vectors.data_formats import Vector2, Vector3
from .vectors.constants import ALL_AXES_VEC_2D, ALL_AXES_VEC
from .constants import ALL_AXES_2D, ALL_AXES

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


def get_signed_value(source_value: Vector2 | Vector3) -> Vector2 | Vector3:
    """
    Args:
        source_value:

    Returns:
        given value multiplied by -1
    """
    # return [-1 * a for a in source_value]
    return -source_value


def get_axis_from_vector_2d(vector_axis: Vector2) -> str | None:
    """
    Args:
        vector_axis: 2D vector

    Returns:
        An axis name from 2D axis vector
    """
    # try:
    #     return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    # except Exception:
    #     raise ValueError(
    #         '{} is not a valid vector axis value'.format(vector_axis))
    if len(vector_axis) != 2:
        raise ValueError(f'Expected 2D vector, got: {vector_axis}')
    matching_indexes = []
    for i, ref_axis in enumerate(ALL_AXES_VEC_2D):
        matching = True
        for test_value, ref_value in zip(vector_axis, ref_axis):
            if not test_value == ref_value:
                matching = False
        if matching:
            matching_indexes.append(i)
    if not matching_indexes:
        LOGGER.error(f'Unable to get axis from vector: {vector_axis}. '
                     f'Returning None.')
        return None
    if len(matching_indexes) > 1:
        raise ValueError(f'More than one ({len(matching_indexes)}) reference '
                         f'axis matches input axis {vector_axis}')
    matching_index = matching_indexes[0]
    return ALL_AXES_2D[matching_index]


def get_axis_from_vector(vector_axis: Vector3) -> str:
    """
    Args:
        vector_axis: 3d vector

    Returns:
        Axis name from 3D axis vector
    """
    # try:
    #     return lib.ALL_AXES[lib.ALL_AXES_VEC.index(vector_axis)]
    # except Exception:
    #     raise ValueError(
    #         '{} is not a valid vector axis value'.format(vector_axis))
    if len(vector_axis) != 3:
        raise ValueError(f'Expected 3D vector, got: {vector_axis}')
    matching_indexes = []
    for i, ref_axis in enumerate(ALL_AXES_VEC):
        matching = True
        for test_value, ref_value in zip(vector_axis, ref_axis):
            if not test_value == ref_value:
                matching = False
        if matching:
            matching_indexes.append(i)

    if len(matching_indexes) > 1:
        raise ValueError(f'More than one ({len(matching_indexes)}) reference '
                         f'axis matches input axis {vector_axis}.')
    return ALL_AXES[matching_indexes[0]]


def get_axis_from_name(axis_name: str) -> Vector3:
    try:
        return ALL_AXES_VEC[ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError(f'{axis_name} is not a valid axis name')
