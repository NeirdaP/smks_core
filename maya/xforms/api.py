import operator
from functools import reduce
from typing import Iterable

from maya import cmds as mc
from maya.api import OpenMaya as om
from maya.api._OpenMaya_py2 import MMatrix

from smks_core.exceptions import ParallelError


def get_lines_intersection_point(a1, a2, b1, b2):
    """
    Find the intersection point of 2 non-parallel lines.
    line_a is defined by points a1 and a2.
    line_b is defined by points b1 and b2.
    Note: the intersection point may be outside the range of the given segments.
    :param a1: first point coordinates of line a
    :type a1: tuple, list
    :param a2: second point coordinates of line a
    :type a2: tuple, list
    :param b1: first point coordinates of line b
    :type b1: tuple, list
    :param b2: second point coordinates of line b
    :type b2: tuple, list
    :return: intersection point coordinates
    :rtype: tuple, list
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

    # Calculate the parameter values for the intersection point
    t = (vector_b_start - vector_a_start) * (direction_b ^ cross_product) / \
        (cross_product * cross_product)
    u = (vector_b_start - vector_a_start) * (direction_a ^ cross_product) / \
        (cross_product * cross_product)

    # Calculate the intersection point
    intersection_point = vector_a_start + (t * direction_a)

    return [intersection_point.x, intersection_point.y, intersection_point.z]


def get_oriented_pivot_from_loop() -> MMatrix:
    """
    Returns:


    Use:

    if __name__ == "__main__":
    pivot_matrix = get_pivot()

    loc = cmds.spaceLocator()[0]
    cmds.xform(loc, matrix=pivot_matrix)
    """
    sel = mc.ls(sl=True, flatten=True)
    vertices = mc.ls(mc.polyListComponentConversion(sel, toVertex=True),
                       flatten=True)

    if len(vertices) < 3:
        raise RuntimeError("At least 3 vertices should be selected.")

    # let's gather the position of each selected vertex as an MVector
    # to make the math easier down the line
    positions = []
    for vert in vertices:
        position = om.MVector(mc.xform(vert, query=True, worldSpace=True,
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
