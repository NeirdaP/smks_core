from typing import Optional, List

from smks_core.src.logging import LOGGER
from smks_core.src.maya.enums import MayaSide
from smks_core.src.python.maths.vectors.data_formats import Vector3D
from smks_core.src.python.object_types import check_type


class SideName:
    """Side full name ('left', 'right', 'center')"""
    CENTER = str(MayaSide.CENTER).lower()
    LEFT = str(MayaSide.LEFT).lower()
    RIGHT = str(MayaSide.RIGHT).lower()
    NONE = str(MayaSide.NONE).lower()
    EXPLICIT_CENTER = 'explicit_center'
    SPECIAL_CENTER = 'special_center'


def get_mirror_side_name(side: SideName) -> Optional[SideName]:
    """
    Args:
        side: side name

    Returns:
        The opposite side name from given side name, if Any.
    """
    LOGGER.info('Getting mirror_side_name...')
    LOGGER.info(f'side: {side}')
    try:
        check_type(side, str, 'side')
        index = MIRROR_SIDES.index(side)
        mirror_index = 1 - index
        result = MIRROR_SIDES[mirror_index]
        LOGGER.info(f'result: {result}')
        return result
    except ValueError as e:
        LOGGER.error(str(e))
        LOGGER.warning(f'{side} is not sided and will be returned has a '
                       f'mirror side.')
    return None


def get_ordered_sides(side) -> List[SideName]:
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


def get_side_from_position(position: Vector3D) -> SideName:
    if position.x > 0:
        return SideName.LEFT
    elif position.x < 0:
        return SideName.RIGHT
    else:
        return SideName.EXPLICIT_CENTER


MIRROR_SIDES = SideName.LEFT, SideName.RIGHT
EXTENDED_SIDES = list(MIRROR_SIDES) + [SideName.CENTER, ]
