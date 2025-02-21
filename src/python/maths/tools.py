import math
from typing import Iterable, Tuple, List, cast, Union, NamedTuple

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.exceptions import NodeOperationError
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.python.lists import check_lists_are_the_same_length
from smks_core.src.python.maths.data_formats import Vector2D, Vector3D
from smks_core.src.python.maths.enums import Operation
from smks_core.src.python.maths.constants import (ALL_AXES_2D, ALL_AXES_VEC_2D,
                                                  ALL_AXES, ALL_AXES_VEC)


def get_scaled_position(
        position: Tuple[float, float, float],
        scale: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """For 3d position and scale."""
    return  cast(Tuple, [p * s for p, s in zip(position, scale)])


def get_scaled_positions(
        positions: List[Tuple[float, float, float]],
        scale: Tuple[float, float, float]) -> List[Tuple[float, float, float]]:
    """For 3d position and scale."""
    return [get_scaled_position(_, scale) for _ in positions]


def get_higher_val(values):
    higher = 0
    for value in values:
        if value > higher:
            higher = value
    return value


# def get_sign(axis):
#     logger = LOGGER.getLogger('Math')
#     LOGGER.setLevel(LOGGER.INFO)
#     sign = None
#     x, y, z = axis
#     LOGGER.debug('x: {}'.format(x))
#     LOGGER.debug('y: {}'.format(y))
#     LOGGER.debug('z: {}'.format(z))
#     if x and not y and not z:
#         return x / abs(x)
#     elif not x and y and not z:
#         return y / abs(y)
#     elif not x and not y and z:
#         return z / abs(z)
#     else:
#         return False
#     return sign


def get_sign(axis):
    """Get sign."""
    LOGGER.debug('Getting sign from: {}...'.format(axis))
    sign = None
    tol = 0.0001
    for value in axis:
        LOGGER.debug('{}value: {}'.format(SPACE, value))
        if value:
            new_value = value / abs(value)
            LOGGER.debug('{}new_value: {}'.format(SPACE * 2, new_value))
            if new_value < -tol or new_value > tol:
                if sign:
                    message = 'sign already has a value'
                    LOGGER.debug('{}{}'.format(SPACE * 3, message))
                    RuntimeError(message)
                sign = new_value
                LOGGER.debug('{}sign: {}'.format(SPACE * 3, sign))
    LOGGER.debug('{}Returning sign: {}'.format(SPACE, sign))
    return sign


def get_distance_between_positions(position_a, position_b):
    if not position_a or not position_b:
        raise RuntimeError('please provide at least 2 positions')
    if len(position_a) != 3 or len(position_b) != 3:
        raise RuntimeError(
            'positions must be 3 floats lists [float, float, float].')
    # result = 0
    # for a, b in zip(position_a, position_b):
    #     result += math.pow(a - b, 2)
    # return math.sqrt(result)
    distance = math.sqrt((position_b[0] - position_a[0]) ** 2
                         + (position_b[1] - position_a[1]) ** 2
                         + (position_b[2] - position_a[2]) ** 2)
    return distance


def is_close(a, b, rel_tol=1e-09, abs_tol=0.0):
    return abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)


def compare_values(value_a, value_b, tolerance=0.0001):
    """
    return True if both values are the same according to tolerance
    """
    if (abs(value_a) - abs(value_b)) < tolerance:
        return True
    return False


def compare_list_values(list_a, list_b, tolerance=0.0001):
    LOGGER.debug('Comparing 2 lists...')
    check_lists_are_the_same_length(list_a, list_b)
    values_are_close = []
    for a, b in zip(list_a, list_b):
        LOGGER.debug(f'{a}, {b}')
        values_are_close.append(compare_values(a, b, tolerance=tolerance))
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
        result = compare_values(a, b, tolerance=tolerance)
        if not result:
            similar_lists = False
    return similar_lists


def get_max_distance(points_list):
    """
    Return the max distance found between two points in the given points_list
    using brute force O(n^2)
    :param points_list: list of 3-dimensional point coordinates
    :type points_list: list((float, float, float), ...)
    :return: maximum distance value between the furthest away points
    :rtype: float
    """
    LOGGER.info(f'Getting max distance from {len(points_list)} points_list')
    max_val = float(0)
    max_range = len(points_list)
    for i in range(max_range):
        for j in range(i + 1, max_range):
            distance = get_distance_between_positions(points_list[i],
                                                      points_list[j])
            max_val = distance if distance > max_val else max_val
            LOGGER.debug(f'max_val is now {max_val}')

    LOGGER.info(f'Final max_val: {max_val}')
    return max_val


def get_coordinates_average(coordinates3d_list):
    """Return an average 3-dimensional position from all given coordinates."""
    LOGGER.debug(f'coordinates3d_list: {coordinates3d_list}')
    if not coordinates3d_list:
        LOGGER.error('Please provide a list of 3D coordinates (x, y, z).')
        return []

    x_positions = []
    y_positions = []
    z_positions = []
    for x, y, z in coordinates3d_list:
        x_positions.append(x)
        y_positions.append(y)
        z_positions.append(z)
    LOGGER.debug(f'x_positions: {x_positions}')
    LOGGER.debug(f'y_positions: {y_positions}')
    LOGGER.debug(f'z_positions: {z_positions}')

    average_position = (
        sum(x_positions) / len(x_positions),
        sum(y_positions) / len(y_positions),
        sum(z_positions) / len(z_positions)
    )
    return average_position


def mult_mtx_pos(mtx, pos):
    # mtx [0:15]
    # pos [0:2]
    return [
        mtx[0] * pos[0] + mtx[4] * pos[1] + mtx[8] * pos[2] + mtx[12],
        mtx[1] * pos[0] + mtx[5] * pos[1] + mtx[9] * pos[2] + mtx[13],
        mtx[2] * pos[0] + mtx[6] * pos[1] + mtx[10] * pos[2] + mtx[14]
    ]


def normalize(value, old_range=(0, 10), new_range=(0, 1)):
    """
    Return a normalized value from old_range to new_range
    Default ranges are:
    Old: [0-10]
    New: [0-1]
    """
    old_min, old_max = old_range
    new_min, new_max = new_range
    old_range_width = old_max - old_min
    new_range_width = new_max - new_min
    return (float(value - old_min) / old_range_width) * new_range_width


def get_normalized_vector(
        vector_3d: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """
    Return a normalized version of vector_3d in which the highest possible
    value is 1.
    Args:
        vector_3d: 3D vector

    Returns:
        normalized 3d vector

    Raises:
        ValueError: if vector_3d does not have a length of 3.
    """
    if not vector_3d or not len(vector_3d) == 3:
        raise ValueError(f'Expected a 3d vector, got: {vector_3d} of type: '
                         f'{type(vector_3d)}')
    x, y, z = vector_3d
    magnitude = math.sqrt(x ** 2 + y ** 2 + z ** 2)
    if magnitude == 0:
        raise ValueError("Cannot normalize a zero vector")

    return x / magnitude, y / magnitude, z / magnitude


def perpendicular_vector(v1, v2):
    """
    Get a perpendicular 3D vector from 2 non parallel given 3D vectors.
    :param v1: first 3D vector
    :type v1: (int, int, int), [int, int, int]
    :param v2: second 3D vector
    :type v2: (int, int, int), [int, int, int]
    :return: perpendicular 3D vector
    :rtype: [int, int, int]
    """
    # Find the cross product of the two vectors
    perpendicular_vec = [v1[1] * v2[2] - v1[2] * v2[1],
                         v1[2] * v2[0] - v1[0] * v2[2],
                         v1[0] * v2[1] - v1[1] * v2[0]]

    # Normalize the resulting vector
    # perpendicular_mag = (perpendicular_vec[0]**2 +
    #                      perpendicular_vec[1]**2 +
    #                      perpendicular_vec[2]**2)**0.5
    # perpendicular_vec = [perpendicular_vec[0]/perpendicular_mag,
    #                      perpendicular_vec[1]/perpendicular_mag,
    #                      perpendicular_vec[2]/perpendicular_mag]
    return get_normalized_vector(perpendicular_vec)  # Output: [1.0, 0.0, 0.0]


def get_dot_product(coord1: Iterable, coord2: Iterable) -> float:
    """

    Args:
        coord1: Normalized 3D vector
        coord2: 3D Vector

    Returns:

    """
    dot_product = 0
    for val1, val2 in zip(coord1, coord2):
        dot_product += val1 * val2
    return dot_product


def get_difference_vector(initial_point: Iterable,
                          terminal_point: Iterable) -> list:
    """
    Calculate the 3D vector originating from initial_point and terminating at
    terminal_point.
    Args:
        initial_point: location in space from which the vector originates.
        terminal_point: location in space where the vector terminates.

    Returns:
        Difference 3D vector.
    """
    return [end - start for end, start in zip(terminal_point, initial_point)]


def float_range(start: float, end: float, num_values: int) -> list:
    """

    Args:
        start: start float value.
        end: end float value.
        num_values: amount of interpolated in-between values

    Returns:

    """
    # Ensure num_steps is at least 2 to have a start and end value
    num_values = max(num_values, 2)

    # Calculate the step size for interpolation
    step_size = (end - start) / (num_values - 1)

    # Generate interpolated floating-point values within the specified range
    return [start + i * step_size for i in range(num_values)]


def get_end_position(start: Tuple[float, float, float],
                     direction: Tuple[float, float, float],
                     length: float) -> Tuple[float, float, float]:
    """
    Calculate the end position of a 3D line segment given a start position,
    direction vector, and length value.
    """
    norm_direction = get_normalized_vector(direction)
    result = tuple(a + b * length for a, b in zip(start, norm_direction))
    return cast(Tuple[float, float, float], result)


def get_axis_from_vector(vector_axis):
    """
    Return an axis name from 3D axis vector
    :param vector_axis: £d vector axis
    :type vector_axis: tuple, list
    :return: axis name
    :rtype: str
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
            LOGGER.debug('Found matching axis: {}'.format(ref_axis))
            matching_indexes.append(i)

    if len(matching_indexes) > 1:
        raise ValueError(
            'More than one ({}) reference axis matches input axis {}'.format(
                len(matching_indexes), vector_axis))
    return ALL_AXES[matching_indexes[0]]


def get_axis_from_vector_2d(vector_axis):
    """
    Return an axis name from 2D axis vector
    :param vector_axis: £d vector axis
    :type vector_axis: tuple, list
    :return: axis name
    :rtype: str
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
            LOGGER.debug('Found matching axis: {}'.format(ref_axis))
            matching_indexes.append(i)
        else:
            LOGGER.info(f'ref_axis: {ref_axis} does not match vector_axis: '
                        f'{vector_axis}')
    if not matching_indexes:
        return None
    if len(matching_indexes) > 1:
        raise ValueError(f'More than one ({len(matching_indexes)}) reference '
                         f'axis matches input axis {vector_axis}')
    matching_index = matching_indexes[0]
    LOGGER.info(f'matching_index: {matching_index}')
    return ALL_AXES_2D[matching_index]


def get_axis_from_name(axis_name):
    try:
        return ALL_AXES_VEC[ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError(f'{axis_name} is not a valid axis name')


def get_has_min_value(operation: Operation) -> bool:
    if operation is Operation.ADD:
        return False
    elif operation is Operation.MULT:
        return True
    else:
        raise NodeOperationError(f'Expected {Operation} as an operator, got '
                                 f'{operation}')


def get_dv(operation: Operation, factor: float=None) -> float:
    """
    Return the default value associated with a neutral offset depending on
    the operation:
    - 1 for multiply operation (x * 1 = x)
    - 0 for addition operation (x + 0 = x)
    Args:
        operation: operation to be performed (ADD or MULT)
        factor: optional factor (MULT mode only).

    Returns:
        Either 0, if Operation is ADD, or 1 if Operation is MULT.
    """
    if operation is Operation.ADD:
        return 0
    elif operation is Operation.MULT:
        # factor = get_operation_value(operation)
        if factor:
            return 1 / factor
        return 1
    else:
        raise NodeOperationError(f'Expected {Operation} as an operator, got '
                                 f'{operation}')


def get_symmetric_value(source_value: Tuple[float, float, float],
                        mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR):
    """
    Args:
        source_value:
        mirror_vector:

    Returns:
        given source value multiplied by mirror vector
    """
    return [sv * mv for sv, mv in zip(source_value, mirror_vector)]


def get_signed_value(source_value) -> List:
    """
    Args:
        source_value:

    Returns:
        given value multiplied by -1
    """
    return [-1 * a for a in source_value]


def get_center_from_dimensions(bbox: Union[Vector2D, Vector3D],
                               dimensions: Union[Vector2D, Vector3D]) -> List[
    float]:
    """

    Args:
        bbox: (x_min, y_min) or (x_min, y_min, z_min)
        dimensions: (width, height) or (width, height, depth)

    Returns:

    """
    return [b + d * .5 for b, d in zip(bbox, dimensions)]


class BoundingBox(NamedTuple):
    min_x: float  # Minimum x-coordinate (left)
    min_y: float  # Minimum y-coordinate (bottom)
    min_z: float
    max_x: float  # Maximum x-coordinate (right)
    max_y: float  # Maximum y-coordinate (top)
    max_z: float


class Dimensions(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate
    depth: float  # z-coordinate
