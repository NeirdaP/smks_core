from smks_core.logging import LOGGER, SPACE, slog
import pymel.core as pm
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import shapes
from smks_core.utils.maya.xforms import MayaXforms, PM_TRANSFORM_TYPES


def connect_attribute(source_attr, dest_attr, force=False):
    """Connect Attribute."""
    LOGGER.debug("Connecting '{}' -> '{}'".format(source_attr, dest_attr))
    source_split_attr = attributes.split_attr(source_attr)
    dest_split_attr = attributes.split_attr(dest_attr)
    if len(source_split_attr) != len(dest_split_attr):
        raise IndexError(
            'Different amounts of elementary attrs have been found'
            ' for source ({}) and destination ({}) attrs!'
            .format(source_attr, dest_attr))
    for src_at, dest_at in zip(source_split_attr, dest_split_attr):
        pm.connectAttr(src_at, dest_at, force=force)


def unlocked_connect_attr(source_attr, destination_attr):
    """
    Unlock given source and destination attributes, if locked, connect them,
    and then lock them again (if locked in the first place).
    :param source_attr: attribute that should be the source of the new
    connection.
    :type source_attr: pm.Attribute
    :param destination_attr: attribute that should receive the new connection
    :type destination_attr: pm.Attribute
    """
    attrs = []
    for attr in (source_attr, destination_attr):
        if isinstance(attr, str):
            attrs.append(pm.Attribute(attr))
        elif isinstance(attr, pm.Attribute):
            attrs.append(attr)
        else:
            raise TypeError(f'Expected either a str or a pm.Attribute, '
                            f'got {attr} (type: {type(attr)}).')
    locks = []
    for attr in attrs:
        locks.append(attr.get(lock=True))
        attr.set(lock=False)
    pm.connectAttr(*attrs)
    for attr, lock in zip(attrs, locks):
        attr.set(lock=lock)


@decorators.undoable
def connect_meshes(source_msh, dest_msh):
    source_attr = attributes.get_outMesh_attr(source_msh)
    dest_attr = attributes.get_inMesh_attr(dest_msh)
    LOGGER.debug('Connecting {} -> {}'.format(source_attr, dest_attr))
    pm.connectAttr(source_attr, dest_attr)


def get_connected_mshs(item, valid_types=(pm.nt.Mesh, )):
    # get connections
    connections = []

    connected_mshs = []
    for connection in connections:
        LOGGER.info('{}- {}'.format(SPACE * 1, connection))
        if type(connection) not in valid_types:
            connected_mshs += get_connected_mshs(connection)


def get_in_msh(item, i=0):
    in_msh_attr = attributes.get_inMesh_attr(item)
    slog('Listing {} connections...'.format(in_msh_attr))
    connections = pm.listConnections(
        in_msh_attr, p=False, s=True, d=False, skipConversionNodes=True)
    for connection in connections:
        slog(connection, o=1, i=i)
    return connections


def select_in_msh(items):
    connected_mshs = []
    for item in items:
        in_msh = get_in_msh(item)
        LOGGER.debug('{}- {}: {}'.format(SPACE, item, in_msh))
        connected_mshs.append(in_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items haveconnected input meshes')
    pm.select(connected_mshs, r=True)


def get_out_mshs(item, i=0):
    slog('item: {}'.format(item), o=0, i=i)
    out_mshs = []

    out_msh_attr = attributes.get_outMesh_attr(item)
    slog('out_msh_attr: {}'.format(out_msh_attr), o=1, i=i)
    slog(
        'Listing attribute {}\'s connections...'.format(out_msh_attr),
        o=2, i=i)
    connections = pm.listConnections(
        out_msh_attr, p=False, s=False, d=True, skipConversionNodes=True)
    slog(
        'connections: {}'.format(connections if not connections else ''),
        o=3, i=i)
    for connection in connections:
        # Check type of each connection
        cn_type = type(connection)
        slog('- {} (type: {})'.format(connection, cn_type), o=4, i=i)
        if shapes.is_mesh(connection):
            slog(
                'Connection {} is of type {}!'.format(connection, cn_type),
                o=5, i=i)
            out_mshs.append(connection)
        else:
            slog(
                'Connection {} is not of type {} ({}).'.format(
                    connection, pm.nt.Mesh, cn_type), o=5, i=i)
    if not out_mshs:
        for connection in connections:
            out_mshs += get_out_mshs(connection, i=i + 1)
        return out_mshs
    else:
        return out_mshs


def get_out_msh(item):
    out_mshs = get_out_mshs(item)
    if out_mshs:
        if len(out_mshs) > 1:
            raise RuntimeError(
                'Item \'{}\' has more than one out mesh. Use get_out_mshs() '
                'function instead, if you do want to get a list of them.')
        out_msh = out_mshs[0]
        if out_msh:
            if shapes.is_mesh(out_msh):
                return out_msh
    return None


def select_out_msh(items):
    connected_mshs = []
    for item in items:
        out_msh = get_out_msh(item)
        LOGGER.debug('{}- {}: {}'.format(SPACE, item, out_msh))
        connected_mshs.append(out_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items have connected input meshes')
    pm.select(connected_mshs, r=True)


def get_outcoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    outcoming_connections = pm.listConnections(node, p=True, s=False, d=True)
    connection_table = []
    for start_plug in outcoming_connections:
        # Reading where connectio ends
        end_plug = pm.listConnections(start_plug, p=True, s=True, d=False)[0]
        start_plug = attributes.get_alias_attr(start_plug)
        end_plug = attributes.get_alias_attr(end_plug)
        connection_table.append((start_plug, end_plug))
    LOGGER.info('outcoming_connections:')
    for start, end in connection_table:
        LOGGER.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
    return connection_table
    return connection_table


def get_incoming_connections(node):
    """
    :return: list of tuples of each connected couple (source, dest)
    :rtype: list
    """
    incoming_connections = pm.listConnections(node, p=True, s=True, d=False)
    connection_table = []
    for start_plug in incoming_connections:
        # Reading where connectio ends
        end_plug = pm.listConnections(start_plug, p=True, s=False, d=True)[0]
        end_plug = attributes.get_alias_attr(end_plug)
        start_plug = attributes.get_alias_attr(start_plug)
        connection_table.append((start_plug, end_plug))

    LOGGER.info('incoming_connections:')
    for start, end in connection_table:
        LOGGER.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
    return connection_table


@decorators.undoable
def transfer_node_in_connections(old_node, new_node, suffix='_bs'):
    incoming_connections = get_incoming_connections(old_node)

    LOGGER.info('incoming_connections:')
    for start, end in incoming_connections:
        LOGGER.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))

        node = end.node()
        LOGGER.info('node: {} (type: {})'.format(node, type(node)))
        if node.name() != old_node.name():
            raise NameError(
                'node.name() {} != old_node.name() {}'.format(node, old_node))

        attr_name = end.attrName()
        new_end = pm.Attribute('{}.{}{}'.format(new_node, attr_name, suffix))

        LOGGER.info('{}Connecting {} -> {} - ({})'.format(
            SPACE * 2, start, new_end, end))
        try:
            pm.disconnectAttr(start, end)
            pm.connectAttr(start, new_end, f=True)

        except Exception as e:
            print(e)


@decorators.undoable
def transfer_node_out_connections(old_node, new_node, suffix='_bs'):
    outcoming_connections = get_outcoming_connections(old_node)

    LOGGER.info('outcoming_connections:')
    for start, end in outcoming_connections:
        LOGGER.info('{}- {} ({}) -> {} ({})'.format(
            SPACE, start, type(start), end, type(end)))
        node = start.node()
        LOGGER.info('node: {} (type: {})'.format(node, type(node)))
        if node.name() != old_node.name():
            raise NameError(
                'node.name() {} != old_node.name() {}'.format(node, old_node))
        attr_name = start.attrName()
        new_start = pm.Attribute('{}.{}{}'.format(new_node, attr_name, suffix))
        LOGGER.info('{}Connecting ({}) - {} -> {}'.format(
            SPACE * 2, start, new_start, end))
        try:
            pm.connectAttr(new_start, end, f=True)

        except Exception as e:
            print(e)


def convert_constraint_to_direct_connections(items):
    """
    Delete given item's constraints and replace them with attribute to
    attribute connections (translate > translate, etc...)
    :return:
    :rtype:
    """
    for item in items:
        connections = pm.listConnections(item, type='constraint')
        connections = set(connections)
        for constraint in connections:
            if not pm.ls(constraint, type='constraint'):
                continue
            print(f'constraint: {constraint}')
            targets = pm.listConnections(f'{constraint}.target',
                                         type='transform')
            # for target in targets:
            # print(f'target: {target} ({type(target)})')
            controllers = [target for target in targets if
                           not pm.ls(target, type='constraint')]
            controllers = set(controllers)
            print(f'found {len(controllers)} controllers')
            for ctrl in controllers:
                print(f'ctrl: {ctrl} ({type(ctrl)})')


def get_xform_incoming_connection_nodes(transform):
    assert isinstance(transform, PM_TRANSFORM_TYPES), (
        f'Expected a transform of type: {PM_TRANSFORM_TYPES}, '
        f'got: {transform} of type: {type(transform)}.')
    input_connections = set()
    for attr in 'trs':
        connections = pm.listConnections(f'{transform}.{attr}')
        for connection in connections:
            input_connections.add(connection)
        for axis in 'xyz':
            connections = pm.listConnections(f'{transform}.{attr}{axis}')
        for connection in connections:
            input_connections.add(connection)

        return input_connections
