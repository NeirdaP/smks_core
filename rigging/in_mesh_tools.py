import logging
import pymel.core as pm
from smks_core.rigging import attributes


SPACE = ' ' * 4


def get_in_msh(item):
    in_msh_attr = attributes.get_inMesh_attr(item)
    logging.info('Listing {} connections...'.format(in_msh_attr))
    connections = pm.listConnections(in_msh_attr, p=False, s=True, d=False)
    for connection in connections:
        logging.info('{}- {}'.format(SPACE, connection))
    return connections


def get_out_mshs(item):
    out_msh_attr = attributes.get_outMesh_attr(item)
    logging.info('Listing {} connections...'.format(out_msh_attr))
    connections = pm.listConnections(out_msh_attr, p=False, s=False, d=True)
    for connection in connections:
        logging.info('{}- {}'.format(SPACE, connection))
    return connections


def get_out_msh(item):
    out_mshs = get_out_mshs(item)
    if len(out_mshs) > 1:
        raise RuntimeError(
            'Item \'{}\' has more than one out mesh. Use get_out_mshs() '
            'function instead, if you do want to get a list of them.')
    return out_mshs[0] if out_mshs else None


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
        raise RuntimeError('Not all given items haveconnected input meshes')
    pm.select(connected_mshs, r=True)
