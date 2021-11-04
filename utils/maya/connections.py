from smks_core.utils.python import logging_tools
import pymel.core as pm
import maya.cmds as mc
from smks_core.utils.maya import decorators

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def disconnect_attr(source_attr, dest_attr):
    """
    Disconnect given source_attr from dest_attr.
    """
    pm.disconnectAttr(source_attr, dest_attr)


def check_connectable_attribute(attribute):
    """
    Return True if given attribute has no incoming_connection and False
    otherwise.

    """
    LOGGER.info('attribute: {} ({})'.format(attribute, attribute.type()))
    LOGGER.info('Checking for attribute\'s incoming connections...')
    incoming_connections = pm.listConnections(
        attribute, p=True, s=True, d=False)
    if incoming_connections:
        LOGGER.info('incoming_connections')
        for connection in incoming_connections:
            LOGGER.info('{}- {}'.format(SPACE, connection))
        return False
    return True


def get_available_attr_from_multi(attr):
    """
    return the next available attribute in an attribute list
    (attr[0], attr[1])
    :param attr: full path of the list attribute to get available attribute
    :return: full path of the next available attribute
    """
    attr_list = mc.listAttr(attr, multi=True)
    node = attr.split(".")[0]
    multi_attr = attr.split(".")[1]
    if attr_list:
        for at in attr_list:
            if not mc.listConnections(attr):
                return "{}.{}".format(node, at)

    if attr_list:
        index = len(attr_list)
    else:
        index = 0

    return "{}.{}[{}]".format(node, multi_attr, index)


@decorators.undoable
def break_connections(attr, source=True, destination=False, silent=False):
    """Break connections for specified attribute."""
    LOGGER.debug('breaking connections on attr: {}...'.format(attr))
    connections = pm.listConnections(
        attr, p=True, source=source, destination=destination)
    # stored_value = pm.getAttr(attr)
    if not connections:
        if not silent:
            LOGGER.warning('No connection found.')
        return
    for connection in connections:
        LOGGER.debug('{}- {}'.format(SPACE, connection))
        pm.disconnectAttr(connection, attr)
        connection_type = pm.objectType(connection)
        LOGGER.debug(
            '{} checking connection type ({})...'.format(
                SPACE * 2, connection_type))
        if connection_type == 'animCurveTL':
            LOGGER.debug(
                '{}Removing useless anim curve...'.format(SPACE * 3))
            pm.delete(connection.split('.')[0])
        else:
            LOGGER.debug(
                '{}connection_type {} != from {}.'.format(
                    SPACE * 3, connection_type, 'animCurveTL'))
