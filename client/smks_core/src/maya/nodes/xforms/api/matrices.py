import operator
from functools import reduce
from typing import List, Tuple

from maya import cmds
from maya.api.OpenMaya import (MMatrix, MVector, MSpace, MTransformationMatrix,
                               MEulerRotation)

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.data_formats import check_matrix_is_valid
from smks_core.src.maya.nodes.xforms.constants import (
    LEFT_HANDED_TRANSFORMATION_MATRIX)
from smks_core.src.maya.nodes.xforms.enums import MirrorMethod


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
        input_matrix: List[float]) -> Tuple[MVector, MVector, MVector]:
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


def get_flat_matrix_from_m_matrix(input_mmatrix: MMatrix) -> List[float]:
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


def get_mirrored_position_matrix(input_matrix: List[float]):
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


def get_left_handed_matrix(input_matrix: List[float]) -> List[float]:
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


def get_mirror_joint_behavior_matrix(input_matrix: List[float]) -> List[float]:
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



def get_mirrored_matrix(input_matrix: List[float],
                      method: MirrorMethod) -> List[float]:
    if method is MirrorMethod.MAYA_MIRROR_JOINT_BEHAVIOR:
        return get_mirror_joint_behavior_matrix(input_matrix)
    elif method is MirrorMethod.MAYA_MIRROR_JOINT_ORIENTATION:
        return get_mirror_joint_orientation_matrix(input_matrix)
    elif method is MirrorMethod.LEFT_HANDED_MIRROR:
        return get_left_handed_matrix(input_matrix)
    raise RuntimeError(f'method: {method} is invalid.')
