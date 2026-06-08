# Standard Libraries
from typing import Any

# Maya
from maya import cmds
import maya.api.OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import (list_to_tuples,
                                             ensure_lists_cardinality)

# Local
from .constants import MULTI_ATTRIBUTE_TYPES, DECOMPOSED_MATRIX, CHANNEL_AXES
from .lock_utils import (ensure_attribute_is_unlocked,
                         restore_attribute_lock_state, unlock_attr, lock_attr)
from .validator_utils import check_attribute


def split_attr(attr: str):
    """
    Split Attr.

    Return a list containing single children attributes from any given
    attr example: 'xxx.rotate' --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ].
    """
    attr = str(attr)
    LOGGER.debug(f'attr: {attr}')

    object_name = attr.split('.')[0]
    attr_type = cmds.getAttr(attr, type=True)

    if attr_type not in MULTI_ATTRIBUTE_TYPES:
        return [attr, ]

    children_attrs = cmds.listAttr(attr, c=True)[1:]
    return [f"{object_name}.{_}" for _ in children_attrs]


def ensure_not_already_connected(source_attribute: str,
                                 destination_attribute: str):
    existing_connections = list_connections(destination_attribute)
    if existing_connections and source_attribute in existing_connections:
        message = (f'element {source_attribute} is already connected to '
                   f'{destination_attribute}. Skipping connection.')
        raise ConnectionError(message)


def connect_attributes(source_attribute: str,
                       destination_attribute: str,
                       force: bool = True,
                       lock: bool = False):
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
    dest_lock_state = ensure_attribute_is_unlocked(destination_attribute)

    source_split_attr = split_attr(source_attribute)
    dest_split_attr = split_attr(destination_attribute)
    ensure_lists_cardinality(source_split_attr, dest_split_attr)

    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        ensure_not_already_connected(src_at, dest_at)
        cmds.connectAttr(src_at, dest_at, force=force)

    if lock is True:
        dest_lock_state = True  # User lock override
    restore_attribute_lock_state(destination_attribute, dest_lock_state)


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


def list_connections(attribute: str,
                     connections: bool=False,
                     destination: bool=True,
                     exact_type: bool=True,
                     full_node_name: bool=True,
                     plugs: bool=False,
                     shapes: bool=False,
                     skip_conversion_nodes: bool=False,
                     source: bool=True,
                     node_type: str | None=None,
                     ) -> list[str]:
    return cmds.listConnections(attribute,
                                connections=connections,
                                destination=destination,
                                exactType=exact_type,
                                fullNodeName=full_node_name,
                                plugs=plugs,
                                shapes=shapes,
                                skipConversionNodes=skip_conversion_nodes,
                                source=source,
                                type=node_type or '') or []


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

    raise ConnectionError(f'Expected a single connection in attribute named '
                          f'\'{attribute}\', got {amount}.')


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


def get_input_connections_from_attribute(attribute: str) -> list[str]:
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
    raw_connections = cmds.listConnections(attribute, d=False, s=True, p=True,
                                           connections=True) or []
    return list_to_tuples(raw_connections)


def connect_multiple_attrs(source_attrs, dest_attrs):
    ensure_lists_cardinality(source_attrs, dest_attrs)
    for src, dest in zip(source_attrs, dest_attrs):
        connect_attributes(src, dest)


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


def connect_transform_attributes(leader: str, follower: str,
                                 channels: list[str]):
    if not isinstance(channels, (list, tuple)):
        raise TypeError(f"Expected list or tuple, got: {channels=}")
    for channel in channels:
        if not channel in DECOMPOSED_MATRIX:
            raise ValueError(f'Expected {DECOMPOSED_MATRIX}, got: {channel}.')
        for axis in CHANNEL_AXES.get(channel, AXES):
            attr = f'{channel}{axis}'
            connect_attributes(f'{leader}.{attr}',
                               f'{follower}.{attr}')


def connect_scales(leader: str, follower: str):
    for axis in AXES:
        attr = f"s{axis}"
        connect_attributes(f"{leader}.{attr}",f"{follower}.{attr}")


def get_plug_index(attribute: str):
    sel = om.MSelectionList()
    sel.add(attribute)
    plug = sel.getPlug(0)

    if plug.isElement:
        index = plug.logicalIndex()
        return index


def disconnect_potentially_locked_attrs(source, destination):
    """
    Allows to disconnect attributes, whether they are locked, or not,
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
