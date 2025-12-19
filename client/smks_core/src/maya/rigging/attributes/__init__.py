"""Attributes."""
from typing import List

from pymel.core import PyNode

from smks_core.src.maya.core.nodes.attributes.validator_utils import check_input_attrs
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_attribute_lists)
from smks_core.src.maya.core.nodes.attributes.get.pymel import get_node_attrs
from smks_core.src.maya.core.nodes.attributes.set.pymel import (
    set_dest_attrs_from_source_attrs)
from smks_core.src.smks_utils.python.lists import (get_matching_items,
                                                   get_mismatching_items, get_alt_items,
                                                   check_lists_are_the_same_length)

from smks_core.src.smks_utils.python import check_types


#  __                       __          ___ ___  __     __       ___  ___  __
# /__` |  |\/| | |     /\  |__)     /\   |   |  |__) | |__) |  |  |  |__  /__`
# .__/ |  |  | | |___ /~~\ |  \    /~~\  |   |  |  \ | |__) \__/  |  |___ .__/
def get_nodes_matching_attributes(
        item1: PyNode,
        item2: PyNode) -> tuple[List[str], tuple[List[str], List[str]]]:
    """

    Args:
        item1:
        item2:

    Returns:
        A list of matching attributes, and, if any, a zipped list of
        mismatching attributes
    """
    # source_attributes
    attributes1 = get_node_attrs(item1, ignore_parents_for_multi=True)
    attributes2 = get_node_attrs(item2)

    matching_attributes = get_matching_items(attributes1, attributes2)
    mismatching_attributes = get_mismatching_items(attributes1, attributes2)
    return matching_attributes, mismatching_attributes

def get_alt_attributes_from_mismatching_attributes(
        matching_attributes: tuple[str],
        mismatching_attributes1: tuple[str],
        mismatching_attributes2: tuple[str],
        search, replace) -> tuple[List[str], List[str]]:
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

    check_lists_are_the_same_length(source_attributes, destination_attributes)
    return source_attributes, destination_attributes


def treat_similar_attributes(source_item, destination_item, action,
                             search=None, replace=None):
    """Treat similar attributes."""
    matching_attrs, mismatching_attrs = get_nodes_matching_attributes(
            source_item, destination_item)
    source_attributes, destination_attributes = (
        get_alt_attributes_from_mismatching_attributes(tuple(matching_attrs),
                                                       mismatching_attrs,
                                                       search, replace))
    check_input_attrs(source_attributes, destination_attributes)

    source_attrs = [f'{source_item}.{attr}' for attr in source_attributes]
    dest_attrs = [f'{destination_item}.{attr}'
                  for attr in destination_attributes]
    if action == 'connect':
        # connect_attributes
        connect_attribute_lists(source_attrs, dest_attrs)
    elif action == 'update':
        set_dest_attrs_from_source_attrs(source_attrs, dest_attrs)


def update_similar_attributes(source_item, destination_item, search=None,
                              replace=None):
    """Update similar attributes."""
    treat_similar_attributes(source_item, destination_item, 'update',
                             search=search, replace=replace)


def connect_similar_attributes(source_item, destination_item, search=None,
                               replace=None):
    """Connect similar attributes."""
    treat_similar_attributes(source_item, destination_item, 'connect',
                             search=search, replace=replace)
