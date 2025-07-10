import math
from typing import List, Iterable, Union, Type, Tuple

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.python.maths.constants import (ALL_AXES_VEC, ALL_AXES,
                                                  ALL_AXES_VEC_2D, ALL_AXES_2D)
from smks_core.src.python.maths.vectors.data_formats import (Vector3, Vector2,
                                                             Dimensions3,
                                                             Dimensions2,
                                                             BoundingBox2,
                                                             BoundingBox3)
from smks_core.src.python.object_types import check_type


def get_scaled_position(position: Vector3,
                        scale: Vector3) -> Vector3:
    """For 3d position and scale."""
    return  Vector3(*[p * s for p, s in zip(position, scale)])


def get_scaled_positions(positions: Vector3, scale: Vector3) -> Vector3:
    """For 3d position and scale."""
    return Vector3(*[get_scaled_position(_, scale) for _ in positions])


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


def get_max_distance(points_list: List[Vector3]) -> float:
    """

    Args:
        points_list: list of 3-dimensional point coordinates

    Returns:
        The max distance found between two points in the given points_list
        using brute force O(n^2)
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


def get_normalized_vector(vector: Vector3) -> Vector3:
    """
    Return a normalized version of vector_3d in which the highest possible
    value is 1.
    Args:
        vector: 3D vector

    Returns:
        normalized 3d vector

    Raises:
        ValueError: if vector_3d does not have a length of 3.
    """
    check_type(vector, Vector3, 'vector_3d')
    if not vector or not len(vector) == 3:
        raise ValueError(f'Expected a 3d vector, got: {vector} of type: '
                         f'{type(vector)}')
    magnitude = math.sqrt(vector.x ** 2 + vector.y ** 2 + vector.z ** 2)
    if magnitude == 0:
        raise ValueError("Cannot normalize a zero vector")
    return Vector3(*[_ / magnitude for _ in vector])


def perpendicular_vector(v1: Vector3, v2: Vector3) -> Vector3:
    """
    Get a perpendicular 3D vector from 2 non-parallel given 3D vectors.
    Args:
        v1: first 3D vector
        v2: second 3D vector

    Returns:
        perpendicular 3D vector
    """
    # Find the cross product of the two vectors
    perpendicular_vec = Vector3(v1[1] * v2[2] - v1[2] * v2[1],
                                v1[2] * v2[0] - v1[0] * v2[2],
                                v1[0] * v2[1] - v1[1] * v2[0])
    return get_normalized_vector(perpendicular_vec)  # Output: [1.0, 0.0, 0.0]


def get_dot_product(coord1: Iterable, coord2: Iterable) -> float:
    """
    Computes the dot product of two 3D vectors.

    Args:
        coord1 (Iterable): A normalized 3D vector (i.e., a vector with unit
        length).
        coord2 (Iterable): A 3D vector.

    Returns:
        float: The dot product of the two vectors.

    Example:
        >>> get_dot_product([1, 0, 0], [3, 4, 0])
        3
    """
    dot_product = 0
    for val1, val2 in zip(coord1, coord2):
        dot_product += val1 * val2
    return dot_product


def vectors_are_aligned(vector_a, vector_b):
    dot_product = get_dot_product(vector_a, vector_b)
    LOGGER.info(f'\tdot product: {dot_product}')
    return dot_product > 0  # vectors are aligned


def vectors_are_opposite(vector_a, vector_b):
    """
    checks for general directional opposition, not strict anti-parallelism.
    Args:
        vector_a:
        vector_b:

    Returns:
    """
    dot_product = get_dot_product(vector_a, vector_b)
    LOGGER.info(f'\tdot product: {dot_product}')
    return dot_product < 0  # vectors are opposite


# def vectors_are_antiparallel(vector_a, vector_b):
#     """
#     "Opposite" might imply they are exactly anti-parallel (i.e., one is the
#     negative of the other, like [1, 0] and [-1, 0]).
#
#     Args:
#         vector_a:
#         vector_b:
#
#     Returns:
#
#     """
#     norm_a = get_magnitude(vector_a)
#     norm_b = get_magnitude(vector_b)
#     dot_product = get_dot_product(vector_a, vector_b)
#     return dot_product == -norm_a * norm_b


def vectors_are_perpendicular(vector_a, vector_b):
    dot_product = get_dot_product(vector_a, vector_b)
    LOGGER.info(f'\tdot product: {dot_product}')
    # return dot_product == 0  # vectors are perpendicular
    return abs(dot_product) < 1e-9  # vectors are perpendicular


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


def get_end_position(start: Vector3,
                     direction: Vector3,
                     length: float) -> Vector3:
    """
    Calculate the end position of a 3D line segment given a start position,
    direction vector, and length value.
    """
    norm_direction = get_normalized_vector(direction)
    return Vector3(*[a + b * length for a, b in zip(start, norm_direction)])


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
            LOGGER.debug('Found matching axis: {}'.format(ref_axis))
            matching_indexes.append(i)

    if len(matching_indexes) > 1:
        raise ValueError(
            'More than one ({}) reference axis matches input axis {}'.format(
                len(matching_indexes), vector_axis))
    return ALL_AXES[matching_indexes[0]]


def get_axis_from_vector_2d(vector_axis: Vector2) -> str:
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
            LOGGER.info(f'Found matching axis: {ref_axis}')
            matching_indexes.append(i)
        else:
            LOGGER.debug(f'ref_axis: {ref_axis} does not match vector_axis: '
                        f'{vector_axis}')
    if not matching_indexes:
        LOGGER.error(f'Unable to get axis from vector: {vector_axis}. '
                     f'Returning None.')
        return None
    if len(matching_indexes) > 1:
        raise ValueError(f'More than one ({len(matching_indexes)}) reference '
                         f'axis matches input axis {vector_axis}')
    matching_index = matching_indexes[0]
    LOGGER.info(f'matching_index: {matching_index}')
    return ALL_AXES_2D[matching_index]


def get_axis_from_name(axis_name: str) -> Vector3:
    try:
        return ALL_AXES_VEC[ALL_AXES.index(axis_name)]
    except Exception:
        raise ValueError(f'{axis_name} is not a valid axis name')


def get_symmetric_value(source_value: Vector3,
                        mirror_vector: Vector3=MIRROR_VECTOR) -> Vector3:
    """
    Multiply source_value by mirror vector, using hadamard_product to get
    mirror value.
    Args:
        source_value:
        mirror_vector:

    Returns:
        Mirror position Vector3
    """
    return source_value.hadamard_product(mirror_vector)
    # return Vector3(*[sv * mv for sv, mv in zip(source_value, mirror_vector)])


def get_mirror_local_position(source_world_position: Vector3,
                              mirror_vector: Vector3,
                              parent_world_position: Vector3) -> Vector3:
    """
    Subtracts parent_position from world mirror position to get a local mirror
    position Vector3.
    Args:
        source_world_position:
        mirror_vector:
        parent_world_position:

    Returns:
        local mirror position Vector3
    """
    world_mir_pos = get_symmetric_value(source_world_position, mirror_vector)
    return world_mir_pos.subtract_vector(parent_world_position)


def get_data_type_from_inputs(
        bbox: Union[BoundingBox2, BoundingBox3],
        dimensions: Union[Dimensions2, Dimensions3])\
        -> Union[Type[Vector2], Type[Vector3]]:
    """
    Convenient function to get the appropriate 2D or 3D Vector data format
    from given inputs.
    Args:
        bbox: BoundingBox2 or BoundingBox3 instance
        dimensions: Dimensions2 or Dimensions3 instance
    Returns:
        Type Vector2 or Vector3 based on given input arguments
    Raises:
        ValueError: If both arguments are not either 2D or 3D.
    """
    if isinstance(bbox, BoundingBox2) and isinstance(dimensions, Dimensions2):
        return Vector2
    elif isinstance(bbox, BoundingBox3) and isinstance(dimensions,
                                                       Dimensions3):
        return Vector3
    else:
        raise ValueError(f'Expected 2 Vector2D, or Vector3D, got: {bbox}, '
                         f'{dimensions}.')


def get_center_from_dimensions(
        bbox: Union[BoundingBox2, BoundingBox3],
        dimensions: Union[Dimensions2, Dimensions3]) \
        -> Union[Vector2, Vector3]:
    """
    Args:
        bbox: (x_min, y_min) or (x_min, y_min, z_min)
        dimensions: (width, height) or (width, height, depth)

    Returns:

    """
    check_type(bbox, (BoundingBox2, BoundingBox3), 'bbox')
    check_type(dimensions, (Dimensions2, Dimensions3), 'dimensions')
    data_type = get_data_type_from_inputs(bbox, dimensions)
    return data_type(*[b + d * .5 for b, d in zip(bbox, dimensions)])


def get_coordinates_average(coordinates3d_list) -> Vector3:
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
    return Vector3(*average_position)


def get_sign(axis: Union[Vector2, Vector3]) -> float:
    """Get sign."""
    sign = None
    tol = 0.0001
    for value in axis:
        if value:
            new_value = value / abs(value)
            if new_value < -tol or new_value > tol:
                if sign:
                    RuntimeError('sign already has a value')
                sign = new_value
    return sign


def get_orient_vectors_from_matrix(
        matrix: List[float]) -> Tuple[Vector3, Vector3, Vector3]:
    """
    Args:
        matrix: 16 float values list or tuple

    Returns:
        x, y and z orientation vectors from given matrix

    """
    return (Vector3(*matrix[0:3]),      # X axis
            Vector3(*matrix[4:7]),      # Y axis
            Vector3(*matrix[8:11]))     # Z axis


def get_facing_ratios(matrix: Iterable, ref_vector: Vector3):
    """
    1 = straight up, 0 = 90 degrees from up, -1 = straight down
    Args:
        matrix:
        ref_vector:

    Returns:
        List of facing ratios for x, y and z axes based on given matrix
    """
    orient_vectors = get_orient_vectors_from_matrix(matrix)
    return Vector3(*[_.dot_product(ref_vector)  for _ in orient_vectors])
