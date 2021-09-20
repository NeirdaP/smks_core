import logging
import pymel.core as pm
from smks_core.rigging import attributes


SPACE = ' ' * 4


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = '{}{}{}'.format(SPACE * (i + o), message, suffix)
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)


def get_in_msh(item, i=0):
    in_msh_attr = attributes.get_inMesh_attr(item)
    slog('Listing {} connections...'.format(in_msh_attr))
    connections = pm.listConnections(
        in_msh_attr, p=False, s=True, d=False, skipConversionNodes=True)
    for connection in connections:
        slog(connection, o=1, i=i)
    return connections


def is_mesh(item, indent=0):
    logging.info('{}Checking if item \'{}\' is a Mesh...'.format(
        SPACE * (0 + indent), item.type()))

    if item is None:
        logging.warning(
            '{}Given item is \'{}\'.'.format(SPACE * (1 + indent), item))
        return False
    elif isinstance(item, pm.nt.Mesh):
        logging.info('{}It is a {}!'.format(SPACE * (1 + indent), item.type()))
        return True
    elif isinstance(item, (pm.nt.Transform, pm.nt.Joint)):
        logging.info('{}It is a {}: Looking for shapes...'.format(
            SPACE * (1 + indent), item.type()))
        shapes = item.getShapes(noIntermediate=True)
        logging.info('{}shapes: {}'.format(
            SPACE * (2 + indent), shapes if shapes else ''))
        for shape in shapes:
            logging.info('{}- {}'.format(SPACE * (3 + indent), shape))
            if isinstance(shape, pm.nt.Mesh):
                logging.info('{}item {} is a {}!'.format(
                    SPACE * (4 + indent), shape.type(), item.type()))
                return True
    else:
        logging.info('{}It is not a Mesh but a {} node.'.format(
            SPACE * (1 * indent), item.type()))

        return False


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
        if is_mesh(connection):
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


def get_connected_mshs(item, valid_types=(pm.nt.Mesh, )):
    # get connections
    connections = []

    connected_mshs = []
    for connection in connections:
        logging.info('{}- {}'.format(SPACE * 1, connection))
        if type(connection) not in valid_types:
            connected_mshs += get_connected_mshs(connection)


def get_out_msh(item):
    out_mshs = get_out_mshs(item)
    if out_mshs:
        if len(out_mshs) > 1:
            raise RuntimeError(
                'Item \'{}\' has more than one out mesh. Use get_out_mshs() '
                'function instead, if you do want to get a list of them.')
        out_msh = out_mshs[0]
        if out_msh:
            if is_mesh(out_msh):
                return out_msh
    return None


def select_in_msh(items):
    connected_mshs = []
    for item in items:
        in_msh = get_in_msh(item)
        logging.debug('{}- {}: {}'.format(SPACE, item, in_msh))
        connected_mshs.append(in_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items haveconnected input meshes')
    pm.select(connected_mshs, r=True)


def select_out_msh(items):
    connected_mshs = []
    for item in items:
        out_msh = get_out_msh(item)
        logging.debug('{}- {}: {}'.format(SPACE, item, out_msh))
        connected_mshs.append(out_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items have connected input meshes')
    pm.select(connected_mshs, r=True)
