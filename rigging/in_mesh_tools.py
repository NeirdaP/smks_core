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
    connections = pm.listConnections(in_msh_attr, p=False, s=True, d=False)
    for connection in connections:
        slog(connection, o=1, i=i)
    return connections


def is_mesh(item, indent=0):
    if isinstance(item, pm.nt.Mesh):
        logging.info('item {} is a mesh!'.format(item))
        return True
    if item is None:
        return False
    else:
        logging.info('item {} is not a mesh ({}).'.format(item, type(item)))
        shapes = item.getShapes(noIntermediate=True)
        for shape in shapes:
            logging.info('{}shape: {}'.format(SPACE * (2 + indent), shape))
            if isinstance(shape, pm.nt.Mesh):
                logging.info('item {} is a mesh transform!'.format(item))
                return True
        return False


def get_out_mshs(item, i=0):
    slog('item: {}'.format(item), o=0, i=i)
    out_msh_attr = attributes.get_outMesh_attr(item)
    out_mshs = []
    slog('out_msh_attr: {}'.format(out_msh_attr), o=1, i=i)
    slog(
        'Listing attribute {}\'s connections...'.format(out_msh_attr),
        o=2, i=i)
    connections = pm.listConnections(out_msh_attr, p=False, s=False, d=True)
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
