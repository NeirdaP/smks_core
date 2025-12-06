
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.linguistics import SideName

# Local Relative Imports
from .constants import MIRROR_SIDES, EXTENDED_SIDES


def get_mirror_side_name(side: SideName) -> SideName | None:
    """
    Args:
        side: side name

    Returns:
        The opposite side name from given side name, if Any.
    """
    try:
        check_type(side, str, 'side')
        index = MIRROR_SIDES.index(side)
        mirror_index = 1 - index
        result = MIRROR_SIDES[mirror_index]
        return result
    except ValueError as e:
        LOGGER.error(str(e))
        LOGGER.warning(f'{side} is not sided and will be returned has a '
                       f'mirror side.')
    return None


def get_ordered_sides(side) -> list[SideName]:
    """
    Args:
        side: side name to put first in the list.

    Returns:
        A list of all sides, with given side as the first index.
    """
    _side = side.lower()
    ordered_sides = EXTENDED_SIDES
    ordered_sides.pop(ordered_sides.index(_side))
    ordered_sides.insert(0, _side)
    return ordered_sides


def get_side_from_position(position: Vector3) -> SideName:
    if position.x > 0:
        return SideName.LEFT
    elif position.x < 0:
        return SideName.RIGHT
    else:
        return SideName.EXPLICIT_CENTER
