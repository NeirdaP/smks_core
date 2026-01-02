# Standard Libraries
from typing import Any

# Maya
from maya import cmds
import maya.api.OpenMaya as om

# Pymel
from pymel import core as pm
from pymel.core import Attribute

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import (check_type, list_to_tuples,
                                             check_lists_are_the_same_length)

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Local
from .validator_utils import check_input_attrs, check_attribute
from .get.pymel import split_attr
from .lock_utils import (ensure_attribute_is_unlocked,
                         restore_attribute_lock_state)


def disconnect_attr(source_attr, dest_attr):
    """
    Disconnect given source_attr from dest_attr.
    """
    pm.disconnectAttr(source_attr, dest_attr)


def get_available_attr_from_multi(attr: str) -> str:
    """
    return the next available attribute in an attribute list
    (attr[0], attr[1])
    Args:
        attr: full path of the list attribute to get available attribute

    Returns:
        Full path of the next available attribute
    """
    attr_list = cmds.listAttr(attr, multi=True)
    node = attr.split('.')[0]
    multi_attr = attr.split('.')[1]
    if attr_list:
        for at in attr_list:
            if not cmds.listConnections(attr):
                return f'{node}.{at}'

    if attr_list:
        index = len(attr_list)
    else:
        index = 0

    return f'{node}.{multi_attr}[{index}]'


def get_connections(attribute: str) -> list[str]:
    return cmds.listConnections(attribute) or []


def get_input_connections(attribute: str | Attribute):
    """
    Args:
        attribute: attribute to get inputs from

    Returns:
         List of input connections
    """
    return pm.listConnections(attribute, p=True, s=True, d=False)


def get_output_connections(attribute: str | Attribute):
    """
    Args:
        attribute: attribute to get outputs from

    Returns:
        List of output connections
    """
    return pm.listConnections(attribute, p=True, s=False, d=True)


@undoable
def break_connections(attr, source=True, destination=False, silent=False):
    """Break connections for specified attribute."""
    connections = pm.listConnections(attr, p=True, source=source,
                                     destination=destination)
    # stored_value = pm.getAttr(attr)
    if not connections:
        if not silent:
            LOGGER.warning('No connection found.')
        return
    for connection in connections:
        pm.disconnectAttr(connection, attr)
        connection_type = pm.objectType(connection)
        if connection_type == 'animCurveTL':
            pm.delete(connection.split('.')[0])


def dependencies_of(objects, level=-1):
    """
    Find dependencies for a list of objects up to a specified depth.

    This function traverses the input list of objects and gathers all unique
    upstream dependencies. It uses a stack-based approach to avoid processing
    the same object more than once. The `level` parameter controls the maximum
    depth to traverse.

    Parameters:
    - objects (list): A list of objects to find dependencies for.
    - level (int, optional): Maximum depth to traverse. If -1, traverses all
      levels. Default is -1.

    Returns:
    - list: A list of all unique dependencies found up to the specified depth.

    Notes:
    - This function uses a set to track visited objects, avoiding cycles and
      duplicate processing.
    - The function fetches dependencies using a function `cmds.listConnections`.
      Ensure this function is defined and available in the environment where
      this code runs.
    - A `level` of zero means only the given objects are considered, so no
      additional dependencies are added.
    - The function operates in breadth-first fashion.

    Example:
    >>> deps = dependencies_of(['node1', 'node2'], level=2)
    >>> print(deps)
    ['dep1', 'dep2', 'dep3']

    """
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=False, s=True)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
            current_level -= 1
    return dependencies


def dependent_of(objects: list, level=-1) -> list:
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=True, s=False)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
            current_level -= 1
    return dependencies


def filter_connection(connection, attr_filter) -> bool:
    for filter_attr in attr_filter:
        connection_attr_name = connection.attrName()
        LOGGER.info(f'looking if filter_attr ({filter_attr}) == '
                    f'connection_attr_name ({connection_attr_name}).')
        if filter_attr == connection.attrName():
            LOGGER.info('returning True.')
            return True
    LOGGER.info('Connection did not pass the filter. Returning False.')
    return False


def get_connected_elements(attribute: str) -> list[str]:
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


def get_element_name(attribute: Any) -> str | None:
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

    raise ConnectionError(f'Expected a single connection in '
                                       f'attribute named \'{attribute}\', got '
                                       f'{amount}.')


def get_output_connections_from_attribute(attribute: str) -> list[str]:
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


def connect_attribute_lists(source_attrs: list[Attribute],
                            dest_attrs: list[Attribute], force=False):
    """Connect attributes."""
    # check_input_attrs(source_attrs, dest_attrs)
    check_lists_are_the_same_length(source_attrs, dest_attrs)
    [connect_attributes(s, d, force=force) for s, d in zip(source_attrs,
                                                          dest_attrs)]


def disconnect_attribute_lists(source_attrs: list[Attribute],
                               dest_attrs: list[Attribute]):
    """Connect attributes."""
    check_input_attrs(source_attrs, dest_attrs)
    [disconnect_attr(s, d) for s, d in zip(source_attrs, dest_attrs)]


def connect_attributes(source_attribute: str | Attribute,
                       destination_attribute: str | Attribute,
                       force: bool=True, lock: bool=False):
    """
    Connect source_attribute to destination_attribute
    Args:
        source_attribute:
        destination_attribute:
        force: Forces the connection. If the destination is already connected,
        the old connection is broken and the new one made.
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.

    Returns:

    """
    if not isinstance(source_attribute, Attribute):
        source_attribute = pm.PyNode(source_attribute)
        if not isinstance(source_attribute, Attribute):
            raise TypeError(f'Expected a Maya attribute, got: '
                            f'{source_attribute}')

    if not isinstance(destination_attribute, Attribute):
        destination_attribute = pm.PyNode(destination_attribute)
        if not isinstance(destination_attribute, Attribute):
            raise TypeError(f'Expected a Maya attribute, got: '
                            f'{destination_attribute}')

    dest_attr_str = str(destination_attribute)
    dest_lock_state = ensure_attribute_is_unlocked(dest_attr_str)
    if dest_lock_state:
        LOGGER.info(f'Unlocking destination_attribute: {dest_attr_str} for '
                    'connection...')
        destination_attribute.set(lock=False)

    # source_attribute.set(lock=False)  # TODO - is it necessary?

    LOGGER.info(f'Connecting {source_attribute} -> {destination_attribute} ('
                f'force={force}, lock={lock})')
    source_split_attr = split_attr(source_attribute)
    dest_split_attr = split_attr(destination_attribute)
    if len(source_split_attr) != len(dest_split_attr):
        raise IndexError('Different amounts of elementary attrs have been '
                         f'found for source ({source_attribute}) and '
                         f'destination ({destination_attribute}) attrs!')
    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        pm.connectAttr(src_at, dest_at, force=force)
    restore_attribute_lock_state(dest_attr_str, dest_lock_state)


def connect_attr(src: str, dst: str):
    sel = om.MSelectionList()

    sel.add(src)
    src_plug = sel.getPlug(0)

    sel.clear()
    sel.add(dst)
    dst_plug = sel.getPlug(0)

    dg_mod = om.MDGModifier()
    dg_mod.connect(src_plug, dst_plug)
    dg_mod.doIt()


def connect_transform_attributes(leader: str, follower: str, channels: str):
    check_type(channels, str, channels)
    for channel in channels:
        if not channel in 'trs':
            raise ValueError(f'Expected t, r or s, got: {channel}')
        for axis in AXES:
            attr = f'{channel}{axis}'
            source = f'{leader}.{attr}'
            destination = f'{follower}.{attr}'
            LOGGER.info(f'Connecting {source} -> {destination}')
            cmds.connectAttr(source, destination)


def connect_scales(pattern):
    """Connect Scales on a pattern-based joints list."""
    joints = cmds.ls(pattern, sn=True)

    LOGGER.info(f'joints ({len(joints)}):')
    for jnt in joints:
        cmds.connectAttr('stretch_ratio_divide_md.outputX', f'{jnt}.scaleX')


def get_plug_index(attribute: str):
    sel = om.MSelectionList()
    sel.add(attribute)
    plug = sel.getPlug(0)

    if plug.isElement:
        index = plug.logicalIndex()
        return index
