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


def select_in_msh(items):
    connected_mshs = []
    for item in items:
        in_msh = get_in_msh(item)
        logging.debug('{}- {}: {}'.format(SPACE, item, in_msh))
        connected_mshs.append(in_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items haveconnected input meshes')
    pm.select(connected_mshs, r=True)
