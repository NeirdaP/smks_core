from pymel import core as pm

from smks_core.src.maya.core.nodes.attributes.get.pymel import get_out_mesh_attr
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.logging.utils import slog

# Local Relative Imports
from .utils import is_mesh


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


def get_out_mshs(item, i=0):
    slog(f'item: {item}', o=0, i=i)
    out_mshs = []

    out_msh_attr = get_out_mesh_attr(item)
    slog(f'out_msh_attr: {out_msh_attr}', o=1, i=i)
    slog('Listing attribute {}\'s connections...'.format(out_msh_attr), o=2,
         i=i)
    connections = pm.listConnections(out_msh_attr, p=False, s=False, d=True,
                                     skipConversionNodes=True)
    slog('connections: {}'.format(connections if not connections else ''),
         o=3, i=i)
    for connection in connections:
        # Check type of each connection
        cn_type = type(connection)
        slog(f'- {connection} (type: {cn_type})', o=4, i=i)
        if is_mesh(connection):
            slog(f'Connection {connection} is of type {cn_type}!',
                 o=5, i=i)
            out_mshs.append(connection)
        else:
            slog(f'Connection {connection} is not of type {pm.nt.Mesh} '
                 f'({cn_type}).', o=5, i=i)
    if not out_mshs:
        for connection in connections:
            out_mshs += get_out_mshs(connection, i=i + 1)
        return out_mshs
    else:
        return out_mshs


def select_out_msh(items):
    connected_mshs = []
    for item in items:
        out_msh = get_out_msh(item)
        LOGGER.debug('{}- {}: {}'.format(SPACE, item, out_msh))
        connected_mshs.append(out_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items have connected input meshes')
    pm.select(connected_mshs, r=True)
