from typing import Optional, List

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION, MIRROR_SIDES, EXTENDED_SIDES)
from smks_core.maya.naming_conventions.enums import (SupaSide)
from smks_core.python.object_types import check_type


def get_mirror_side_name(side: SupaSide) -> Optional[SupaSide]:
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
        return MIRROR_SIDES[mirror_index]
    except ValueError as e:
        LOGGER.error(str(e))
        LOGGER.warning(f'{side} is not sided and will be returned has a '
                       f'mirror side.')
    return None


def get_ordered_sides(side) -> List[SupaSide]:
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


def get_sides():
    return DEFAULT_NAMING_CONVENTION.valid_sides
