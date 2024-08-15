from typing import Iterable

from pymel.core.datatypes import Vector


def get_end_position(start_pos: Iterable, direction: Iterable,
                     length: float) -> Vector:
    start_pos = Vector(start_pos)
    direction = Vector(direction)
    # Step 1: Normalize the direction vector
    normalized_direction = direction.normal()

    # Step 2: Scale the normalized direction vector by the length scalar value
    scaled_direction = normalized_direction * length

    # Step 3: Add the scaled direction vector to the start position vector
    end_pos = start_pos + scaled_direction

    # Return the end position vector
    return end_pos
