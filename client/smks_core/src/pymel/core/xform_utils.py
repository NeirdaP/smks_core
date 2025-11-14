from pymel import core as pm

from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import check_type


# Local Relative Imports
from .nodes.dag.xforms import PM_TRANSFORM_TYPES


def get_xform_incoming_connection_nodes(transform):
    check_type(transform, PM_TRANSFORM_TYPES, "transform")
    input_connections = set()
    for attr in 'trs':
        full_attr = f'{transform}.{attr}'
        connections = pm.listConnections(full_attr)
        for connection in connections:
            input_connections.add(connection)
        for axis in AXES:
            connections = pm.listConnections(f'{full_attr}{axis}')
        for connection in connections:
            input_connections.add(connection)

    return input_connections
