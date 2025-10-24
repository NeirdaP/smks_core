from typing import List

from pymel.core import Attribute, PyNode

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent
from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.src.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.src.smks_utils.python.object_types import check_type


REPORT_ATTRIBUTE_IGNORE_TYPES = ('TdataCompound',)


def report_attribute(new_leader_node: PyNode,
                     original_attribute_holder_node: PyNode,
                     attribute_name: str, prefix: str=None,
                     force_locked: int=-1, indent: int=0) -> Attribute:
    """
    Report attribute named attribute_name from source_item onto
    destination_item
    Args:
        new_leader_node: on which new attribute should be added.
        original_attribute_holder_node: item that already holds the original
        attribute.
        attribute_name:
        prefix:
        force_locked:
        indent: logging indentation depth

    Returns:

    """
    check_type(attribute_name, str)

    if prefix is None:
        prefix = ''

    ind = Indent(indent)
    LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute_instance(
            original_attribute_holder_node, attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    duplicated_attribute = duplicate_attribute(original_attribute,
                                               new_leader_node,
                                               prefix=prefix)

    connect_attributes(duplicated_attribute, original_attribute, force=True,
                       lock=False)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    duplicated_attribute.set(lock=False, channelBox=True)
    duplicated_attribute.set(keyable=True)
    return duplicated_attribute


def report_attributes(source_node: PyNode, destination_node: PyNode,
                      attrs: List[str], prefix=None, force_locked: int=-1):
    """
    Report Attribute.
    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    Args:
        source_node: source item
        destination_node: destination item
        attrs: list of attribute name
        prefix: prefix name to add before the duplicated attribute name
        force_locked: specify the locked attribute behavior (-1 for ignore,
        0 for raising errors when attributes are locked and 1 to force
        unlock and connection).

    Returns:
        List of new attributes
    """
    check_type(attrs, (list, tuple))
    return [report_attribute(source_node, destination_node, attr_name,
                             prefix=prefix, force_locked=force_locked,
                             indent=1) for attr_name in attrs]
