import operator
from functools import reduce
from typing import Iterable, Union, Tuple, List

from maya import cmds
from maya.api import OpenMaya as om

from smks_core.exceptions import ParallelError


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
    vector_a_start = om.MVector(*a1)
    vector_a_end = om.MVector(*a2)

    vector_b_start = om.MVector(*b1)
    vector_b_end = om.MVector(*b2)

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


def get_oriented_pivot_from_loop() -> om.MMatrix:
    """
    Returns:


    Use:

    if __name__ == "__main__":
    pivot_matrix = get_pivot()

    loc = cmds.spaceLocator()[0]
    cmds.xform(loc, matrix=pivot_matrix)
    """
    sel = cmds.ls(sl=True, flatten=True)
    vertices = cmds.ls(cmds.polyListComponentConversion(sel, toVertex=True),
                       flatten=True)

    if len(vertices) < 3:
        raise RuntimeError("At least 3 vertices should be selected.")

    # let's gather the position of each selected vertex as an MVector
    # to make the math easier down the line
    positions = []
    for vert in vertices:
        position = om.MVector(cmds.xform(vert, query=True, worldSpace=True,
                                       translation=True))
        positions.append(position)

    # the center is the average of all the vertex positions
    center = reduce(operator.add, positions) / len(positions)

    # Now let's figure out the orientation

    # Since all our points are supposed to be on the same plane, let's compute
    # the orientation of the triangle represented by our first 3 points
    a, b, c, *_ = positions

    ab = b - a
    ac = c - a

    # The normal of our plane is the cross product of ac and ab
    normal = (ac ^ ab).normal()

    # the last vector needed to build our matrix is
    # the vector perpendicular to the other two vectors
    tertiary = (ab ^ normal).normal()

    return om.MMatrix([ab.x, ab.y, ab.z, 0,
                       normal.x, normal.y, normal.z, 0,
                       tertiary.x, tertiary.y, tertiary.z, 0,
                       center.x, center.y, center.z, 1])


def get_facing_ratios(matrix: Iterable, ref_axis: Iterable) -> list:
    """
    1 = straight up, 0 = 90 degrees from up, -1 = straight down
    Args:
        matrix:
        ref_axis:

    Returns:
        List of facing ratios for x, y and z axes based on given matrix

    """
    x_vector = om.MVector(matrix[0:3])
    y_vector = om.MVector(matrix[4:7])
    z_vector = om.MVector(matrix[8:11])
    world_vector = om.MVector(*ref_axis)
    return [a * world_vector for a in (x_vector, y_vector, z_vector)]


def is_right_handed(transform) -> bool:
    """

    Args:
        transform:

    Returns:
        True if right-handed, False if left-handed
    """
    # Get the world matrix of the transform node
    matrix = cmds.xform(transform, query=True, matrix=True, worldSpace=True)
    m_matrix = om.MMatrix(matrix)

    # Extract the local axes (X, Y, Z) as MVector
    x_axis = om.MVector(m_matrix[0], m_matrix[1], m_matrix[2])
    y_axis = om.MVector(m_matrix[4], m_matrix[5], m_matrix[6])
    z_axis = om.MVector(m_matrix[8], m_matrix[9], m_matrix[10])

    # Compute the cross product of X and Y axes
    cross_product = x_axis ^ y_axis

    # Compare the cross product to the Z axis
    # If they are in the same direction, it's right-handed; otherwise, it's
    # left-handed
    dot_product = cross_product * z_axis
    return dot_product > 0
