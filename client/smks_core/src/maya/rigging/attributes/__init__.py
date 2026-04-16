from __future__ import annotations

"""Attributes."""

from smks_core.src.smks_utils.python.lists import (get_alt_items,
                                                   ensure_lists_cardinality)

from smks_core.src.smks_utils.python import check_types


#  __                       __          ___ ___  __     __       ___  ___  __
# /__` |  |\/| | |     /\  |__)     /\   |   |  |__) | |__) |  |  |  |__  /__`
# .__/ |  |  | | |___ /~~\ |  \    /~~\  |   |  |  \ | |__) \__/  |  |___ .__/
def get_alt_attributes_from_mismatching_attributes(
        matching_attributes: tuple[str],
        mismatching_attributes1: tuple[str],
        mismatching_attributes2: tuple[str],
        search, replace) -> tuple[list[str], list[str]]:
    """
    Resolve matching attributes and mismatching attrs into two compatible
    source and destination lists.
    Args:
        matching_attributes: list of matching attributes
        mismatching_attributes1: first list of mismatching attributes
        mismatching_attributes2: second list of mismatching attributes
        search: str to search from mismatching list
        replace: str to replace with in mismatching list

    Returns:
        Source and Destination lists of attribute names
    """
    check_types(matching_attributes, str, 'matching_attributes')
    check_types(mismatching_attributes1, str, 'mismatching_attributes1')
    check_types(mismatching_attributes2, str, 'mismatching_attributes2')

    source_attributes = list(matching_attributes)
    destination_attributes = list(matching_attributes)

    alt_attributes1, alt_attributes2 = get_alt_items(mismatching_attributes1,
                                                     mismatching_attributes2,
                                                     search, replace)
    source_attributes.extend(alt_attributes1)
    destination_attributes.extend(alt_attributes2)

    ensure_lists_cardinality(source_attributes, destination_attributes)
    return source_attributes, destination_attributes
