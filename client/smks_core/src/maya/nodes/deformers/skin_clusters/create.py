from collections import namedtuple

from pymel import core as pm
from pymel.core import Attribute

from smks_core.src.exceptions import (NoInMeshConnectionError,
                                      TooManyInMeshConnectionsError)

from smks_core.src.smks_utils.logging import LOGGER

Influences = namedtuple('Influences',
                        ['valid', 'missing', 'ignored'])


def check_remaining_connections(attribute: Attribute):
    connections = attribute.listConnections(destination=True, source=False)
    assert not connections, (f'Expected no connection to attribute '
                             f'{attribute}, got: {connections}.')


def disconnect_input_connections(attribute: Attribute):
    """
    disconnect the connection between the skinCluster and the shape's
    inMesh attribute to allow the creation of a new skinCluster without Maya
    issuing any error.
    """
    pm.refresh()
    attribute.disconnect()
    check_remaining_connections(attribute)


def disconnect_previous_skin_cluster(item):
    pm.refresh()
    shape = item.getShape(noIntermediate=True)
    stored_connection = get_in_mesh_connection(shape)
    disconnect_input_connections(shape.inMesh)
    return stored_connection


def get_in_mesh_connection(shape: pm.nt.Shape):
    """
    Store existing connection into the given item's inMesh attribute
    Args:
        shape:

    Returns:

    Raises:
        NoInMeshConnectionError: if no connection can be found in the inMesh
        attribute.
        TooManyInMeshConnectionsError: if more than one connection has been
        found in the inMesh attribute.

    """
    previous_in_mesh_connections = shape.inMesh.listConnections(p=True)
    amount = len(previous_in_mesh_connections)
    if amount != 1:
        message = f'input connection to {shape.inMesh}, got: {amount}.'
        if amount < 1:
            raise NoInMeshConnectionError(f'Expected an {message}')
        elif amount > 1:
            raise TooManyInMeshConnectionsError(f'Expected a single {message}')

    stored_connection = previous_in_mesh_connections[0]
    return stored_connection


def get_orig_shape_from_skin_cluster(extra_skin_cluster):
    """

    Args:
        extra_skin_cluster:

    Returns (pm.nt.Mesh, pm.nt.NurbsCurve): Deformable shape

    """
    orig_geo_connections = extra_skin_cluster.originalGeometry.listConnections(
        p=True, type='shape')
    LOGGER.info(f'orig_geo_connections: {orig_geo_connections}')

    amount = len(orig_geo_connections)
    assert amount == 1, (f'Expected a single input connection to '
                         f'{extra_skin_cluster.originalGeometry}, got: '
                         f'{amount}.')
    orig_attr = orig_geo_connections[0]
    orig_shape = orig_attr.node()
    LOGGER.info(f'orig_shape: {orig_shape}')
    return orig_shape


def connect_stored_connection_to_new_skin_cluster(stored_connection,
                                                  extra_skin_cluster):
    """
    reconnect this existing connection to the new shapeOrig's inMesh
    attribute to allow multiple skinCluster deformations on a single Mesh.
    Args:
        stored_connection:
        extra_skin_cluster:

    Returns:

    """
    stored_connection.connect(extra_skin_cluster.originalGeometry[0],
                              force=True)
    stored_connection.connect(extra_skin_cluster.input[0].inputGeometry,
                              force=True)


def delete_ghost_shape(orig_shape):
    """
    Delete given shape
    Args:
        orig_shape:

    Returns:

    Raises:
        AssertError: if given shape still has connections

    """
    assert not orig_shape.listConnections(), ('Expected a shape without '
                                              f'connections, got: {orig_shape}')
    pm.delete(orig_shape)


def get_names_set(input_list: list):
    names_set = set()
    for item in input_list:
        if isinstance(item, pm.PyNode):
            names_set.add(item.name())
        elif isinstance(item, str):
            names_set.add(item)
        else:
            raise TypeError(f'Unexpected item {item} of type: {type(item)}.')
    return names_set
