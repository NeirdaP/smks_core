import maya.api.OpenMaya as om

import smks_core.src.python.maths.scalars.utils


def get_end_position(start_pos, direction, length):
    # Step 1: Create MVector objects for start position and direction
    start_vector = om.MVector(start_pos.x, start_pos.y, start_pos.z)
    direction_vector = om.MVector(direction.x, direction.y, direction.z)

    # Step 2: Normalize the direction vector
    smks_core.src.python.maths.scalars.utils.normalize()

    # Step 3: Scale the normalized direction vector by the length scalar value
    scaled_direction_vector = direction_vector * length

    # Step 4: Calculate the end position vector by adding scaled direction to start position
    end_vector = start_vector + scaled_direction_vector

    # Step 5: Convert the end vector back to a Maya API MPoint (if needed)
    end_position = om.MPoint(end_vector.x, end_vector.y, end_vector.z)

    return end_position