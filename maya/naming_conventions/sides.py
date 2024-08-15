from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.enums import SupaSides


def get_mirror_side_name(side):
    """
    Get the opposite side from given side name.
    :param side: side name
    :type side: str
    :return: opposite side name
    :rtype: str
    """
    return SupaSides.get_mirror_side_name(side)


def get_ordered_sides(side):
    """
    Return a list of all sides, with given side as first side always. This
    can be useful to deal with both sides in a specific order.
    :param side: side name to put first in the list.
    :type side: str
    :return: list of sides with given side as first index.
    :rtype: list
    """
    return SupaSides.get_ordered_sides(side)


def get_sides():
    return DEFAULT_NAMING_CONVENTION.valid_sides
