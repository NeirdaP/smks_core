from maya import cmds
import pymel.core as pm
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.maya.decorators import undoable


def disconnect_attr(source_attr, dest_attr):
    """
    Disconnect given source_attr from dest_attr.
    """
    pm.disconnectAttr(source_attr, dest_attr)


def is_connectable_attribute(attribute: Attribute) -> bool:
    """
    Return True if given attribute has no incoming_connection and False
    otherwise.

    """
    incoming_connections = pm.listConnections(attribute, p=True, s=True,
                                              d=False)
    if incoming_connections:
        return False
    return True


def get_available_attr_from_multi(attr):
    """
    return the next available attribute in an attribute list
    (attr[0], attr[1])
    :param attr: full path of the list attribute to get available attribute
    :return: full path of the next available attribute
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


def get_input_connections(attribute):
    """
    Return a list of input_connections
    :param attribute: attribute to get inputs from
    :type attribute: Maya Attribute
    :return: list of input connections
    :rtype: list
    """
    return pm.listConnections(attribute, p=True, s=True, d=False)


def get_output_connections(attribute):
    """
    Return a list of output_connections
    :param attribute: attribute to get outputs from
    :type attribute: Maya Attribute
    :return: list of output connections
    :rtype: list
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
