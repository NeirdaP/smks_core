from collections import namedtuple
from typing import Any

from maya import cmds

from pymel import core as pm
from pymel.core import Attribute
<<<<<<< HEAD:maya/deformers/skin_clusters/create.py
from pymel.core.nodetypes import SkinCluster, Shape, Transform, Mesh

from smks_core.exceptions import (MissingInfluencesError,
                                  NoInMeshConnectionError,
                                  TooManyInMeshConnectionsError, NoShapeError,
                                  NoIntermediateShapeError, TooManyShapesError)
=======
from pymel.core.nodetypes import SkinCluster

from smks_core.src.exceptions import (MissingInfluencesError,
                                      NoInMeshConnectionError,
                                      TooManyInMeshConnectionsError, NoShapeError,
                                      NoIntermediateShapeError)
>>>>>>> dev:src/maya/nodes/deformers/skin_clusters/create.py

from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.maya_exceptions import InfluenceOrderError

<<<<<<< HEAD:maya/deformers/skin_clusters/create.py
from smks_core.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.maya.nodes.shapes.get.pymel import get_pymel_deformable
from smks_core.python.lists import (check_list_items_order, get_list_as_string,
                                    get_index_dict)
=======
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_pymel_deformable
from smks_core.src.python.lists import (check_list_items_order, get_index_dict,
                                        get_list_as_string)
>>>>>>> dev:src/maya/nodes/deformers/skin_clusters/create.py


def _can_be_deformed(item) -> bool:
    """
    Verify that given item has valid shapes to be deformed.
    Args:
        item: item to be checked.

    Returns:
        True if all requirements are met.

    Raises:
        NoShapeError: if item does not have any shape.
        NoIntermediateShapeError: if item does not have any noIntermediate
        shape.
    """
    shapes = pm.listRelatives(item, s=True)
    if not shapes:
        raise NoShapeError(f'Expected at least one shape for {item}, got: '
                           f'{shapes}.')

    no_intermediate_shapes = pm.listRelatives(item, s=True, ni=True)
    if not no_intermediate_shapes:
        raise NoIntermediateShapeError(f'Expected no intermediate shapes for '
                                       f'{item}, got: '
                                       f'{no_intermediate_shapes}.')

    amount = len(no_intermediate_shapes)
    if amount > 1:
        for shape in no_intermediate_shapes:
            # prevent copy skin from running on multiple Mesh shapes
            if isinstance(shape, Mesh):
                raise TooManyShapesError(f'Expected exactly 1 intermediate '
                                         f'shape for {item}, got: {amount} '
                                         f'({no_intermediate_shapes}).')
    return True


Influences = namedtuple('Influences',
                             ['valid', 'missing', 'ignored'])


def _get_valid_influences(influences,
                          ignore_missing: bool=False) -> Influences:
    """

    Args:
        influences:
        ignore_missing:

    Returns:

    """
    valid = []
    ignored = []
    missing = []
    for influence in influences:
        influence_candidates = pm.ls(influence, recursive=True)
        if len(influence_candidates) == 1:
            valid_influence = influence_candidates[0]
            valid.append(valid_influence)
        elif influence in influence_candidates:
            for candidate in influence_candidates:
                if candidate.name() == str(influence):
                    valid.append(candidate)
        else:
            message = (f'Expected a valid influence from: {influence}, '
                       f'got: {influence_candidates}.')
            if ignore_missing:
                LOGGER.warning(message)
                ignored.append(influence)
            else:
                LOGGER.error(message)
                missing.append(influence)
    if missing:
        raise MissingInfluencesError(missing)

    errors, report = check_list_items_order(valid, influences)
    if errors:
        reorder_dict = get_index_dict(valid, influences)
        raise InfluenceOrderError(get_list_as_string(errors))

    return Influences(valid, missing, ignored)


def _get_skin_cluster_name(item: Any, extra_part: str = '') -> str:
    """

    Args:
        item: either a str or a Pymel Transform instance.
        extra_part: optional extra_part.

    Returns:
        new_skin_cluster name

    """
    base_name = item if isinstance(item, str) else item.nodeName()
    skin_cluster_name = f'{base_name}{extra_part}_skinCluster'
    if cmds.objExists(skin_cluster_name):
        raise NameError(f'A node named {skin_cluster_name} already exists.')
    return skin_cluster_name


def check_influences_order(skin_cluster, influences):
    sc_influences = pm.skinCluster(skin_cluster, q=True, influence=True)
    sc_influences_str = [f'_' for _ in sc_influences]
    influences_str = [f'_' for _ in influences]
    return check_list_items_order(sc_influences_str, influences_str)


@undoable
def create_skin_cluster(item: pm.nt.Transform,
                        joints: list,
                        name: str=None,
                        ignore_missing: bool=False,
                        extra_part: str='',
                        **kwargs) -> pm.nt.SkinCluster:
    """
    Create a new skinCluster node with given joints as influences.
    Args:
        item: transform of a deformable shaped item (Mesh, NurbsCurve,
        Lattice, etc...).
        joints: influences for the new skinCluster
        name: optional name of the new skinCluster node. If empty,
        an automatic name will be defined from item's name.
        ignore_missing: False to raise an error when an influence is
        missing, True, to create the skinCluster without missing_influences
        (may cause inaccurate result).
        extra_part: optional name extra_part.
        **kwargs: optional keyword arguments to be passed down to the
        skinCluster command.

    Returns:
        newly created skinCluster node.

    Raises:
        MissingInfluenceError: if some of the given joints names do not exist
        or are not unique.
    """
    item = get_pymel_item(item)

    _can_be_deformed(item)

    influences = _get_valid_influences(joints, ignore_missing=ignore_missing)

    name = name if name else _get_skin_cluster_name(item, extra_part)

    pm.select(clear=True)
    if not influences.valid:
        raise MissingInfluencesError(influences.missing)

    valid_influences = influences.valid
    LOGGER.info(f'valid_influences: {valid_influences}')
    LOGGER.info(f'item: {item}')
    LOGGER.info(f'kwargs: {kwargs}')
    inf_names = [f'{_}' for _ in valid_influences]
    LOGGER.info(f'cmds.skinCluster({inf_names}, {item}, tsb=True, '
                f'name=\'{name}\', removeUnusedInfluence=False, **{kwargs}')
    skin_cluster = pm.skinCluster(valid_influences, item, tsb=True, name=name,
                                  removeUnusedInfluence=False, **kwargs)

    check_influences_order(skin_cluster, joints)
    check_influences_order(skin_cluster, valid_influences)

    # TODO - Remove later
    check_skin_cluster_influences(skin_cluster, influences.valid)

    if influences.ignored:
        LOGGER.warning(f'{len(influences.ignored)}/{len(joints)} missing '
                       f'influences have been ignored when creating '
                       f'{skin_cluster}.')
    return skin_cluster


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


def create_extra_skin_cluster(*args, **kwargs):
    """
    - Store existing connection into the given item shape's inMesh attribute
    - disconnect it to allow the creation of a new skinCluster without Maya
    issuing an error
    - reconnect this existing connection to the new
    shapeOrig's inMesh attribute to allow multiple skinCluster deformations
    on a single Mesh.
    Args:
        *args:
        **kwargs:

    Returns:

    """
    item_name = args[0]
    assert item_name, f'Expected an item_name, got: {item_name}.'
    item = get_pymel_deformable(item_name)

    stored_connection = disconnect_previous_skin_cluster(item)

    kwargs['extra_part'] = '_extra'
    extra_skin_cluster = create_skin_cluster(*args, **kwargs)

    orig_shape = get_orig_shape_from_skin_cluster(extra_skin_cluster)
    connect_stored_connection_to_new_skin_cluster(stored_connection,
                                                  extra_skin_cluster)
    delete_ghost_shape(orig_shape)

    return extra_skin_cluster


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


def check_skin_cluster_influences(skin_cluster: SkinCluster,
                                  pre_influences: list):
    """

    Args:
        skin_cluster:
        pre_influences:

    Returns:
        MissingInfluencesError: if pre_influences and post_influences are not
        the same.
    """
    pm.select(clear=True)
    post_influences = pm.skinCluster(skin_cluster, q=True, inf=True)

    pre_influences_set = get_names_set(pre_influences)
    post_influences_set = get_names_set(post_influences)
    LOGGER.info(f'pre_influences_set: {pre_influences_set}')
    LOGGER.info(f'post_influences_set: {post_influences_set}')

    missing_influences = pre_influences_set - post_influences_set  # difference
    LOGGER.info(f'missing_influences: {missing_influences}')
    if missing_influences:
        raise MissingInfluencesError(missing_influences)
