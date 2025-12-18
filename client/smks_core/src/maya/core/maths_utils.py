# Maya
import maya.api.OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.maths import normalize
from smks_core.src.smks_utils.python import check_type


def check_matrix_is_valid(input_matrix: list[float]):
    check_type(input_matrix, list, 'input_matrix')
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
    start_vector = om.MVector(start_pos.x, start_pos.y, start_pos.z)
    direction_vector = om.MVector(direction.x, direction.y, direction.z)

    # Step 2: Normalize the direction vector
    normalize(direction_vector)

    # Step 3: Scale the normalized direction vector by the length scalar value
    scaled_direction_vector = direction_vector * length

    # Step 4: Calculate the end position vector by adding scaled direction to
    # start position
    end_vector = start_vector + scaled_direction_vector

    # Step 5: Convert the end vector back to a Maya API MPoint (if needed)
    end_position = om.MPoint(end_vector.x, end_vector.y, end_vector.z)

    return end_position
