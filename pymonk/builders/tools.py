from typing import List, Any, Optional, Tuple

from maya import cmds
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
import pymel.core as pm

from smks_core.maya.attributes.attribute_types import XFORM_ATTRIBUTES
from smks_core.maya.attributes.lock import lock_attributes
from smks_core.maya.bounding_boxes import (get_items_bounding_box,
                                           get_dimensions_from_b_box,
                                           get_max_bounding_size)
from smks_core.maya.hierarchy import get_transforms_recursive
from smks_core.maya.references.api import (unparent_referenced_relatives,
                                           is_referenced)

from smks_core.pymonk.exceptions import (NodeOperationError,
                                         PymelLimbMultiAttributeError)
from smks_core.pymonk.limbs.maya_limbs.model.tools import is_limb_model


class NodeOperations:
    ADD = 'add'
    MULT = 'mult'


def connect_attr(source_attr: Attribute, destination_attr: Attribute):
    """
    Perform a maya connectAttr function even though the destination
    attribute's lock state is True
    :param source_attr:
    :param destination_attr:
    :return: None
    """
    lock = destination_attr.get(lock=True)
    if lock:
        LOGGER.info(f'Unlocking destination_attr: {destination_attr} for '
                    'connection...')
        destination_attr.set(lock=False)
    pm.connectAttr(source_attr, destination_attr)
    if lock:
        LOGGER.info(f'Re-locking destination_attr: {destination_attr}.')
        destination_attr.set(lock=lock)


def get_operation_name(operation: str) -> str:
    """
    Args:
        operation:

    Returns:
        'add' for '+' or 'mult' for '*'.
    """
    if operation.startswith('+'):
        return NodeOperations.ADD
    elif operation.startswith('*'):
        return NodeOperations.MULT
    else:
        raise NodeOperationError(f'Expected + or * operation, got '
                                 f'{operation}.')


def get_has_min_value(operation: str) -> bool:
    if operation.startswith('+'):
        return False
    elif operation.startswith('*'):
        return True
    else:
        raise NodeOperationError(f'Expected + or * as an operator, got '
                                 f'{operation[0]}')


def get_dv(operation):
    if operation.startswith('+'):
        return 0
    elif operation.startswith('*'):
        factor = get_operation_value(operation)
        if factor:
            return 1 / factor
        return 1
    else:
        raise NodeOperationError(f'Expected + or * as an operator, got '
                                 f'{operation[0]}')


def get_operation_value(operation):
    offset_string = operation[1:]
    LOGGER.info(f'offset_string: {offset_string}')
    return float(offset_string) if offset_string else None


def lock_item_xforms(item):
    xform_attrs = list(XFORM_ATTRIBUTES)
    xform_attrs.append('v')
    lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=True)


def unlock_item_xforms(item):
    xform_attrs = list(XFORM_ATTRIBUTES)
    xform_attrs.append('v')
    lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=False)


def parent_transforms(child, parent, unlock=False):
    """
    Parent Maya transforms nodes.
    Set unlock to True to unlock the child before parenting nodes.
    :param child: (pm.nt.Transform, pm.nt.Joint)
    :param parent: (pm.nt.Transform, pm.nt.Joint)
    :param unlock: (bool)
    """
    LOGGER.info(f'child: {child}')
    lock = pm.lockNode(child, q=True, lock=True)[0]
    assert isinstance(lock, bool), f'Expected a boolean value, got: {lock}'
    if lock and unlock:
        pm.lockNode(child, lock=False)
    pm.parent(child, parent)
    if lock:
        LOGGER.info(f'lock: {lock}')
        pm.lockNode(child, lock=lock)


def get_non_limb_model_elements(elements_names: List[str]) -> List[str]:
    """
    Verify that no limb_model is among the element_names.
    If any, parent them to the world and remove them from the list of
    elements to delete.
    Args:
        elements_names:

    Returns:
        list of safely deletable nodes excluding limb_models.

    """
    return [_ for _ in elements_names if not is_limb_model(_)]


def hide_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(False)


def hide_items(*items):
    for item in items:
        hide_item(item)


def show_item(item: Transform):
    if not item:
        LOGGER.warning(f'{item} does not exist.')
        return
    item.v.set(True)

def show_items(*items):
    for item in items:
        show_item(item)


def unlock_node(node: str, recursive: bool=True):
    """
    Recursively unlocks all nodes in a hierarchy starting from the root node.
    Args:
        node:
        recursive:

    Returns:

    """
    cmds.lockNode(node, lock=False)
    if recursive:
        for child in cmds.listRelatives(node, children=True) or []:
            unlock_node(child)


def delete_elements_by_name(elements_names: List[str]):
    LOGGER.info(f'Deleting {len(elements_names)} elements...')

    # attr = self.get_full_attribute_name(attribute_name)
    # LOGGER.info(f'attr: {attr}')
    #
    # # elements = self.get_elements(attribute_name)
    # elements_names = self.get_elements_name(attribute_name)
    LOGGER.info(f'elements_names: {elements_names}')

    if not elements_names:
        return 0

    non_limb_model_elements = get_non_limb_model_elements(elements_names)

    # make sure that no referenced node are children of the elements to be
    # deleted.
    elements_to_delete = []
    for element in non_limb_model_elements:
        if is_referenced(element):
            LOGGER.warning(f'element: {element} is referenced and will be '
                           f'ignored.')
            continue

        # make sure the none of the elements to delete have referenced
        # relatives that might prevent from deleting them.
        unparent_referenced_relatives(element)

        elements_to_delete.append(element)

    if elements_to_delete:
        # unlock all descendant nodes
        all_descendants = cmds.listRelatives(elements_to_delete,
                                              fullPath=True, ad=True) or []
        if all_descendants:
            cmds.lockNode(all_descendants, lock=False)
        cmds.lockNode(elements_to_delete, lock=False)

        # safely delete elements and all of their children.
        cmds.delete(elements_to_delete)


def list_to_tuples(input_list: list) -> list:
    """
    Convert a list of even length into a list of tuples, where each tuple
    contains consecutive elements from the original list.

    Parameters:
    input_list (list): A list containing an even number of elements.

    Returns:
    list: A list of tuples, where each tuple contains two consecutive elements
          from the input list.

    Raises:
    ValueError: If the input list contains an odd number of elements.

    Example:
    >>> list_to_tuples([1, 2, 3, 4, 5, 6])
    [(1, 2), (3, 4), (5, 6)]
    """
    # Check if the input list length is even
    if len(input_list) % 2 != 0:
        raise ValueError('The input list must contain an even number of '
                         'elements')

    # Slice the list into two lists
    list1 = input_list[::2]  # Elements at even indices
    list2 = input_list[1::2]  # Elements at odd indices

    # Use zip to pair elements from the two lists
    return list(zip(list1, list2))


def is_attribute(attribute: str) -> bool:
    return '.' in attribute


def object_exists(attribute: str) -> bool:
    try:
        return cmds.objExists(attribute) or False
    except RuntimeError as e:
        LOGGER.warning(str(e))
        return False


def check_attribute(attribute: str):
    if not is_attribute(attribute):
        raise AttributeError(f'Expected an attribute containing a ".", got: '
                             f'"{attribute}".')
    if not object_exists(attribute):
        raise AttributeError(f'Attribute: "{attribute}" does not exist.')


def get_connected_elements(attribute: str) -> List[str]:
    """
    Args:
        attribute: attribute name to search connections from

    Returns:
        a list of all connections from given attribute or and empty list.
    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return []

    # get connections from limb model's attribute to connected nodes.
    return cmds.listConnections(attribute, s=False, d=True) or []


def get_element_name(attribute: Any) -> Optional[str]:
    """
    Retrieves the name of the connected element for a given attribute.

    Args:
        attribute (Any): The attribute to check for connected elements.

    Returns:
        Optional[str]: The name of the connected element if one exists,
                       or None if no connected elements are found or if an
                       AttributeError is raised.

    Raises:
        PymelLimbMultiAttributeError: If more than one connected element is
        found.
    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return None

    connected_elements = get_connected_elements(attribute)
    if not connected_elements:
        return None

    amount = len(connected_elements)
    if amount == 1:
        return connected_elements[0]

    raise PymelLimbMultiAttributeError(f'Expected a single connection in '
                                       f'attribute named \'{attribute}\', got '
                                       f'{amount}.')

def unlock_and_return_if_limb_model(element):
    # object_type = cmds.objectType(element)
    # if not object_type in ('transform', 'joint', 'controller'):
    #     raise TypeError('Expected an element of type transform or joint, '
    #                     f'got {element} of type: {object_type}')

    if is_limb_model(element):
        LOGGER.info(f'Connected source element {element} is a limb_model. '
                    f'Unlocking it.')
        cmds.lockNode(element, lock=False)
        return element
    return None


def unlock_attr(attribute) -> bool:
    """
    Unlock an attribute if is it lockedm and return its initial lock state.
    Args:
        attribute: attribute to unlock (only if locked.) and get lock state
        from.

    Returns:
        lock state boolean of attribute.
    """
    lock = cmds.getAttr(attribute, lock=True)
    if lock:
        cmds.setAttr(attribute, lock=False)
    return lock


def lock_attr(attribute, lock: bool):
    """
    Lock attribute, if lock is True.
    Args:
        attribute: attribute to lock.
        lock: boolean lock state
    """
    if lock:
        cmds.setAttr(attribute, lock=True)


def disconnect_potentially_locked_attrs(source, destination):
    """
    Allows to disconnect attributes, wether they are locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        source:
        destination:

    Returns:

    """

    source_lock = unlock_attr(source)
    destination_lock = unlock_attr(destination)

    cmds.disconnectAttr(source, destination)

    lock_attr(source, source_lock)
    lock_attr(destination, destination_lock)


def disconnect_connected_elements(attribute: str) -> List[str]:
    """
    Disconnect nodes that are connected to a limb_model attribute.
    Args:
        attribute: name of the limb_model attribute.

    Returns:

    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return []

    connected_elements = get_connected_elements(attribute)
    output_connections = get_output_connections_from_attribute(attribute)
    LOGGER.info(f'Disconnecting {len(connected_elements)}')
    connected_elements = []
    for source, destination in output_connections:
        LOGGER.info(f'Disconnecting: {source} - | -> {destination}')

        source_node, attribute_name = source.split('.')
        source_limb_model = unlock_and_return_if_limb_model(source_node)

        dest_node, attribute_name = destination.split('.')
        dest_limb_model = unlock_and_return_if_limb_model(dest_node)

        disconnect_potentially_locked_attrs(source, destination)

        # re-lock limb model.
        [cmds.lockNode(limb_model, lock=False)
         for limb_model in (source_limb_model, dest_limb_model) if limb_model]

        connected_elements.append(dest_node)
    return connected_elements


def is_multi_attribute(attribute: str):
    check_attribute(attribute)
    return cmds.addAttr(attribute, q=True, multi=True)


def delete_attr(attribute: str) -> bool:
    """

    Args:
        attribute:

    Returns:

    """
    check_attribute(attribute)

    node = attribute.split('.')[0]
    node_lock = cmds.lockNode(node, q=True, lock=True)[0]
    cmds.lockNode(node, lock=False)
    cmds.setAttr(attribute, lock=False)

    LOGGER.info(f'Deleting attribute: {attribute}')
    cmds.deleteAttr(attribute)
    if cmds.objExists(attribute):
        LOGGER.warning(f'attribute: {attribute} still exists.')
        raise AttributeError(f'Unable to delete attribute: {attribute}.')
    if node_lock:
        cmds.lockNode(node, lock=node_lock)
    return True


def get_output_connections_from_attribute(attribute: str) -> List[str]:
    """
    Args:
        attribute: attribute name to search connections from

    Returns:
        all connections from given attribute or None
    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return []

    # get connections from limb model's attribute to connected nodes.
    raw_connections = cmds.listConnections(attribute, s=False, d=True, p=True,
                                           connections=True) or []
    return list_to_tuples(raw_connections)


def get_height_and_size_from_items(transforms) -> Tuple[float, float]:
    """
    Get the bounding box of given transform's center and return it's height,
    and bigget size
    Args:
        transforms:

    Returns:

    """
    items_recursive = get_transforms_recursive(tuple(transforms))
    bbox = get_items_bounding_box(tuple(items_recursive))
    dimensions = get_dimensions_from_b_box(tuple(bbox))
    height = bbox[4]  ## max Y
    ground_dimensions = dimensions[0], dimensions[2]
    size = get_max_bounding_size(ground_dimensions)
    return height, size
