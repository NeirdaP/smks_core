# standard Libraries
from __future__ import annotations
import operator
from functools import reduce
from typing import Iterable

# Maya
from maya import cmds
from maya.api.OpenMaya import (MPoint, MVector, MMatrix, MTransformationMatrix,
                               MSpace, MEulerRotation)

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import (normalize, Vector3,
                                            compare_list_values)
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.exceptions import ParallelError
from smks_core.src.maya.core.nodes.dag.constants import (
    LEFT_HANDED_TRANSFORMATION_MATRIX, MAYA_IDENTITY)
from smks_core.src.maya.core.enums import MirrorMethod


def check_matrix_is_valid(input_matrix: list[float]):
    check_type(input_matrix, (list, tuple), 'input_matrix')
    if not len(input_matrix) == 16:
        raise ValueError(f'Expected a 16 floats list matrix, got: '
                         f'{input_matrix}')


def filter_fake_list_value(value) -> tuple:
    """
    cmds.getAttr sometimes returns a list containing a single tuple.
    Make sure that the value returned is the tuple and not a list with a
    tuple in it.
    Args:
        value:

    Returns:

    """
    if isinstance(value, list) and len(value) == 1:
        if isinstance(value[0], tuple):
            return value[0]
    return value


def get_end_position(start_pos, direction, length):
    # Step 1: Create MVector objects for start position and direction
    start_vector = MVector(start_pos.x, start_pos.y, start_pos.z)
    direction_vector = MVector(direction.x, direction.y, direction.z)

    # Step 2: Normalize the direction vector
    normalize(direction_vector)

    # Step 3: Scale the normalized direction vector by the length scalar value
    scaled_direction_vector = direction_vector * length

    # Step 4: Calculate the end position vector by adding scaled direction to
    # start position
    end_vector = start_vector + scaled_direction_vector

    # Step 5: Convert the end vector back to a Maya API MPoint (if needed)
    end_position = MPoint(end_vector.x, end_vector.y, end_vector.z)

    return end_position


def aim_up_to_matrix(aim_vector, up_vector):
    aim = MVector(aim_vector[0], aim_vector[1], aim_vector[2]).normal()
    up = MVector(up_vector[0], up_vector[1], up_vector[2]).normal()

    # Calculer les axes X, Y et Z de la matrice de transformation
    x_axis = aim
    z_axis = (up ^ x_axis).normal()
    y_axis = (z_axis ^ x_axis).normal()

    # Créer une matrice de transformation à partir des axes X, Y et Z
    matrix = MMatrix([[x_axis.x, x_axis.y, x_axis.z, 0],
                         [y_axis.x, y_axis.y, y_axis.z, 0],
                         [z_axis.x, z_axis.y, z_axis.z, 0],
                         [0,        0,        0,        1]])
    return matrix


def position_to_matrix(position_vector):
    """
    Return an identity matrix (for orientation) with given position
    :param position_vector: 3D vector position (float, float, float)
    :type position_vector: tuple, list
    :return: identity matrix (for orientation) with given vector position
    :rtype: MMatrix
    """
    pos = MVector(*position_vector)
    matrix = [1, 0, 0, 0,
              0, 1, 0, 0,
              0, 0, 1, 0,
              pos.x, pos.y, pos.z, 1]
    return matrix


def get_lines_intersection_point(
        a1: tuple | list, a2: tuple | list,
        b1: tuple | list, b2: tuple | list) -> tuple[float, float, float]:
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


def get_orient_vectors_from_matrix(matrix) -> tuple[Vector3, Vector3, Vector3]:
    """
    Args:
        matrix: 16 float values list or tuple

    Returns:
        x, y and z orientation vectors from given matrix

    """
    return (Vector3(*matrix[0:3]),      # X axis
            Vector3(*matrix[4:7]),      # Y axis
            Vector3(*matrix[8:11]))     # Z axis


def get_facing_ratios(matrix: Iterable,
                      ref_axis: Vector3) -> tuple[float, float, float]:
    """
    1 = straight up, 0 = 90 degrees from up, -1 = straight down
    Args:
        matrix:
        ref_axis:

    Returns:
        List of facing ratios for x, y and z axes based on given matrix

    """
    x_vector, y_vector, z_vector = get_orient_vectors_from_matrix(matrix)

    # Use the Vector3 dot product operator (@) to return scalar floats
    return x_vector @ ref_axis, y_vector @ ref_axis, z_vector @ ref_axis


def get_oriented_pivot_from_loop() -> MMatrix:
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
        position = MVector(cmds.xform(vert, query=True, worldSpace=True,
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

    return MMatrix([ab.x, ab.y, ab.z, 0,
                    normal.x, normal.y, normal.z, 0,
                    tertiary.x, tertiary.y, tertiary.z, 0,
                    center.x, center.y, center.z, 1])


def get_axes_from_matrix(
        input_matrix: list[float]) -> tuple[MVector, MVector, MVector]:
    """
    Convenient function to get 3 MVector instances from a 16 floats flat
    list matrix to perform vector operations (cross product, dot product, etc.)
    Args:
        input_matrix: 16 floats flat list matrix.

    Returns:
        3 MVector tuple for each axis orientation and scale from input_matrix.

    """
    m_matrix = MMatrix(input_matrix)

    # Extract the local axes (X, Y, Z) as MVector
    rows = m_matrix.get()  # Returns a nested list representing rows

    # Convert rows to MVectors for X, Y, Z axes
    x_axis = MVector(rows[0][:3])  # X-axis (row 0, first 3 elements)
    y_axis = MVector(rows[1][:3])  # Y-axis (row 1, first 3 elements)
    z_axis = MVector(rows[2][:3])  # Z-axis (row 2, first 3 elements)
    return x_axis, y_axis, z_axis


def is_right_handed(transform) -> bool:
    """
    Identify given transform as right or left handed based on its world matrix.
    Args:
        transform:

    Returns:
        True if right-handed, False if left-handed
    """
    # Get the world matrix of the transform node
    matrix = cmds.xform(transform, query=True, matrix=True, worldSpace=True)

    x_axis, y_axis, z_axis = get_axes_from_matrix(matrix)

    # Compute the cross product of X and Y axes
    cross_product = x_axis ^ y_axis

    # Compare the cross product to the Z axis
    # If they are in the same direction, it's right-handed; otherwise, it's
    # left-handed
    dot_product = cross_product * z_axis
    return dot_product > 0


def get_flat_matrix_from_m_matrix(input_mmatrix: MMatrix) -> list[float]:
    """
    Convenient way to convert a nested MMatrix into a 16 float flat list matrix
    Args:
        input_mmatrix: OpenMaya MMatrix instance

    Returns:
        16 floats flat list matrix
    """
    # return [input_mmatrix.getElement(row, col)
    #         for row in range(4)
    #         for col in range(4)]
    return list(input_mmatrix)


def get_mirrored_position_matrix(input_matrix: list[float]):
    # Create a copy of the input matrix to avoid mutating the original
    mirrored_matrix = input_matrix[:]

    translation = MVector(mirrored_matrix[12], mirrored_matrix[13],
                             mirrored_matrix[14])

    # Manually adjust translation to prevent X-mirroring
    translation.x *= -1  # Flip X translation manually

    # Update the matrix with the corrected translation
    mirrored_matrix[12] = translation.x
    mirrored_matrix[13] = translation.y
    mirrored_matrix[14] = translation.z
    return mirrored_matrix


def get_left_handed_matrix(input_matrix: list[float]) -> list[float]:
    """
    Turn input matrix into an OpenMaya MMatrix and multiply it by a
    left-handed transformation MMatrix.
    Args:
        input_matrix: 16 floats list matrix (from cmds.xform(q=True, m=True))

    Returns:
        input_matrix multiplied by left-handed matrix (world space -x).
    """
    check_matrix_is_valid(input_matrix)

    # flip x position first
    mirrored_input_matrix = get_mirrored_position_matrix(input_matrix)

    mirrored_input_m_matrix = MMatrix(mirrored_input_matrix)

    lh_m_matrix = MMatrix(LEFT_HANDED_TRANSFORMATION_MATRIX)
    result_m_matrix = mirrored_input_m_matrix * lh_m_matrix
    LOGGER.info(f'result_m_matrix: {result_m_matrix}')
    return get_flat_matrix_from_m_matrix(result_m_matrix)


def get_mirror_joint_orientation_matrix(input_matrix):
    raise NotImplementedError('Implement first.')


def get_mirror_joint_behavior_matrix(input_matrix: list[float]) -> list[float]:
    """
    Mimic Maya's mirror_joint behavior and output the mirrored matrix
    Returns:
        16 floats list matrix.
    """
    # Convert input list to MMatrix for easier manipulation
    matrix = MMatrix(input_matrix)

    # Convert the matrix to an MTransformationMatrix for easy access to translation, rotation, and scale
    transform_matrix = MTransformationMatrix(matrix)

    # Extract translation, rotation, and scale from the original transformation matrix
    translation = transform_matrix.translation(MSpace.kWorld)
    rotation = transform_matrix.rotation()
    scale = MVector(transform_matrix.scale(MSpace.kWorld))

    # Modify the translation for the mirrored object (negate X translation)
    mirrored_translation = MVector(-translation.x, translation.y, translation.z)

    # Modify the rotation for the mirrored object (apply -180 degrees to X rotation)
    mirrored_rotation = MEulerRotation(-rotation.x + 180, rotation.y, rotation.z)

    # If you are mirroring along the X axis, you might also want to flip the scale along that axis.
    # mirrored_scale = MVector(-scale.x, scale.y, scale.z)

    # Create a new MTransformationMatrix and set the new transformations
    mirrored_matrix = MTransformationMatrix()
    mirrored_matrix.setTranslation(mirrored_translation, MSpace.kWorld)
    mirrored_matrix.setRotation(mirrored_rotation)
    mirrored_matrix.setScale(scale, MSpace.kWorld)

    # Convert the transformed matrix back to a flat 16-element list
    return get_flat_matrix_from_m_matrix(mirrored_matrix.asMatrix())


def get_mirrored_matrix(input_matrix: list[float],
                      method: MirrorMethod) -> list[float]:
    if method is MirrorMethod.MAYA_MIRROR_JOINT_BEHAVIOR:
        return get_mirror_joint_behavior_matrix(input_matrix)
    elif method is MirrorMethod.MAYA_MIRROR_JOINT_ORIENTATION:
        return get_mirror_joint_orientation_matrix(input_matrix)
    elif method is MirrorMethod.LEFT_HANDED_MIRROR:
        return get_left_handed_matrix(input_matrix)
    raise RuntimeError(f'method: {method} is invalid.')


def mirror_transform(transform, method: MirrorMethod) -> list[float]:
    """Mirror given transform"""
    initial_matrix = cmds.xform(transform, q=True, ws=True, matrix=True)
    mirrored_matrix = get_mirrored_matrix(initial_matrix, method=method)
    cmds.xform(transform, ws=True, m=mirrored_matrix)
    return mirrored_matrix


def compare_matrices(matrix1, matrix2):
    """
    Args:
        matrix1: matrix to compared with matrix2.
        matrix2: matrix to compare with matrix1.

    Raises:
        ValueError: if some values at the same index are different between
        given matrices.
    """
    if not all(compare_list_values(matrix1, matrix2)):
        for i1, i2 in zip(matrix1, matrix2):
            LOGGER.debug(f'{i1} {i2}')
        raise ValueError(f'Some values do not match between {matrix1} and '
                         f'{matrix2}.')
    return True


def update_matrix_position(origin_matrix, new_position):
    assert len(new_position) == 3, (f'Expected a 3 dimensional vector position,'
                                    f' got: {new_position} of type: '
                                    f'{type(new_position)}.')
    length = len(origin_matrix)
    assert length == 16, f'Expected a 16 components matrix, got: {length}.'

    output_matrix = list(origin_matrix)
    output_matrix[12:15] = new_position

    length = len(output_matrix)
    assert length == 16, f'Invalid output_matrix size: {length}.'
    return output_matrix


def get_matrix_from_position(position, base_matrix=tuple(MAYA_IDENTITY)):
    if not len(position) == 3:
        raise ValueError(f'Expected a 3 dimensional vector position, got: '
                         f'{position} of type: {type(position)}.')
    matrix = list(base_matrix)
    matrix[12:15] = position
    length = len(matrix)
    if length != 16:
        raise RuntimeError(f'matrix had invalid size {length}')
    return matrix
