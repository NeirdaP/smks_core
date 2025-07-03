from typing import Union, Tuple, List, Iterable

from maya.api.OpenMaya import MVector

from smks_core.src.exceptions import ParallelError


def get_lines_intersection_point(
        a1: Union[Tuple, List], a2: Union[Tuple, List], b1: Union[Tuple, List],
        b2: Union[Tuple, List]) -> Tuple[float, float, float]:
    """
    Find the intersection point of 2 non-parallel lines.
    line_a is defined by points a1 and a2.
    line_b is defined by points b1 and b2.
    The intersection point may be outside the range of the given segments.
    Args:
        a1: first point coordinates of line a
        a2: second point coordinates of line a
        b1: first point coordinates of line b
        b2: second point coordinates of line b

    Returns:
        intersection point coordinates
    """
    # Create Maya vectors for the lines
    vector_a_start = MVector(*a1)
    vector_a_end = MVector(*a2)

    vector_b_start = MVector(*b1)
    vector_b_end = MVector(*b2)

    # Calculate the direction vectors of the lines
    direction_a = vector_a_end - vector_a_start
    direction_b = vector_b_end - vector_b_start

    # Check if the lines are parallel
    cross_product = direction_a ^ direction_b
    if cross_product.length() < 1e-6:
        raise ParallelError('Lines are parallel, no intersection')

    delta = (vector_b_start - vector_a_start)
    square_cross_product = cross_product * cross_product

    # Calculate the parameter values for the intersection point
    t = delta * (direction_b ^ cross_product) / square_cross_product
    u = delta * (direction_a ^ cross_product) / square_cross_product

    # Calculate the intersection point
    intersection_point = vector_a_start + (t * direction_a)

    return intersection_point.x, intersection_point.y, intersection_point.z


def get_orient_vectors_from_matrix(matrix) -> Tuple[MVector, MVector, MVector]:
    """
    Args:
        matrix: 16 float values list or tuple

    Returns:
        x, y and z orientation vectors from given matrix

    """
    return (MVector(matrix[0:3]),      # X axis
            MVector(matrix[4:7]),      # Y axis
            MVector(matrix[8:11]))     # Z axis


def get_facing_ratios(matrix: Iterable, ref_axis: Iterable) -> list:
    """
    1 = straight up, 0 = 90 degrees from up, -1 = straight down
    Args:
        matrix:
        ref_axis:

    Returns:
        List of facing ratios for x, y and z axes based on given matrix

    """
    orient_vectors = get_orient_vectors_from_matrix(matrix)
    ref_vector = MVector(*ref_axis)
    return [_ * ref_vector for _ in orient_vectors]
