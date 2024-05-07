from pymel import core as pm
from pymel.core.nodetypes import SkinCluster

from smks_core.exceptions import MissingInfluencesError, MissingInfluenceError
from smks_core.logging import Indent, LOGGER
from smks_core.maya.deformers.skin_clusters.get import \
    get_existing_skin_cluster
from smks_core.maya.pymel_tools import get_pymel_item
from smks_core.maya.shapes import get_pymel_deformable
from smks_core.python.list_tools import print_list


def create_skin_cluster(item, joints, name='', ignore_missing=False, indent=0,
                        extra_part='', **kwargs):
    """
    Create a new skinCluster node with given joints as influences.
    :param item: transform of a deformable shaped item (Mesh, NurbsCurve,
    Lattice, etc...).
    :type item: pm.nt.Transform
    :param joints: influences for the new skinCluster
    :type joints: list, tuple
    :param name: name of the new skinCluster node. If empty, an automatic
    name will be defined from item's name.
    :type name: str
    :param ignore_missing: False to raise an error when an influence is
    missing, True, to create the skinCluster without missing_influences (may
    cause inaccurate result).
    :type ignore_missing: bool
    :param indent: logging indent level
    :type indent: int
    :param kwargs: optional keyword arguments.
    :type kwargs: dict
    :return: new skinCluster node.
    :rtype: pm.SkinCluster
    :raises:
        MissingInfluenceError: if some of the given joints names do not exist
        or are not unique.
    """
    ind = Indent(indent)
    item = get_pymel_item(item)
    shapes = pm.listRelatives(item, s=True)
    no_intermediate_shapes = pm.listRelatives(item, s=True, ni=True)
    assert no_intermediate_shapes, (f'Expected no intermediate shapes for '
                                    f'{item}, got: {no_intermediate_shapes}')

    LOGGER.info(f"{ind.nt()}Creating skinCluster...")
    LOGGER.info(f'{ind.nt(1)}source_influences: {joints}')
    LOGGER.info(f'{ind.nt(1)}destination_geo: {item}')

    skin_influences = []
    ignored_influences = []
    missing_influences = []
    for jnt in joints:
        try:
            skin_influences.append(get_pymel_item(jnt))
        except pm.MayaNodeError as e:
            if ignore_missing:
                LOGGER.warning(str(e))
                ignored_influences.append(jnt)
            else:
                LOGGER.error(str(e))
                missing_influences.append(jnt)
    if missing_influences:
        LOGGER.error('missing influences:')
        for influence in missing_influences:
            LOGGER.error(f'    - {influence}')
        raise MissingInfluencesError(missing_influences)

    if not name:
        name = f'{item.nodeName()}{extra_part}_skinCluster'

    pm.select(clear=True)
    LOGGER.debug(f'skin_influences: {skin_influences}')
    LOGGER.info(f"pm.skinCluster({[j.name() for j in skin_influences]}, "
                f"'{item}', tsb=True, name='{name}', **{kwargs})")
    if not skin_influences:
        raise MissingInfluenceError(f'Expected at least 1 joint to create a '
                                    f'new skinCluster \'{name}\', got '
                                    f'{joints}.')

    LOGGER.info(f"pm.skinCluster('{skin_influences}', '{item}', tsb=True, "
                f"name='{name}', removeUnusedInfluence=False, **{kwargs})")
    skin_cluster = pm.skinCluster(skin_influences, item, tsb=True, name=name,
                                  removeUnusedInfluence=False, **kwargs)
    post_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    check_skin_cluster_influences(skin_influences, post_influences)

    LOGGER.debug(f'Created sinCluster node: {skin_cluster}')
    if ignored_influences:
        LOGGER.warning(f'{len(ignored_influences)}/{len(joints)} missing '
                       f'influences have been ignored when creating '
                       f'{skin_cluster}.')
    return skin_cluster


def create_extra_skin_cluster(*args, **kwargs):
    """
    - Store existing connection into the given item's inMesh attribute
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

    stored_connection = get_in_mesh_connection(item)
    disconnect_input_connections(item)

    kwargs['extra_part'] = '_extra'
    extra_skin_cluster = create_skin_cluster(*args, **kwargs)

    orig_shape = get_orig_shape_from_skin_cluster(extra_skin_cluster)
    connect_stored_connection_to_new_skin_cluster(stored_connection,
                                                  extra_skin_cluster)
    delete_ghost_shape(orig_shape)

    return extra_skin_cluster


def disconnect_input_connections(item):
    """
    # disconnect it to allow the creation of a new skinCluster without Maya
    # issuing an error
    Returns:

    """
    pm.refresh()
    item.getShape().inMesh.disconnect()


def get_in_mesh_connection(item):
    """
    Store existing connection into the given item's inMesh attribute
    Args:
        item:

    Returns:

    """
    previous_in_mesh_connections = item.inMesh.listConnections(p=True)
    amount = len(previous_in_mesh_connections)
    assert amount == 1, (f'Expected a single input connection to {item.inMesh},'
                         f' got: {amount}.')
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
    post_influences = pm.skinCluster(skin_cluster, q=True, inf=True)

    print_list(pre_influences, 'pre_influences')
    print_list(post_influences, 'post_influences')

    pre_influences_set = set(pre_influences)
    post_influences_set = set([_.name() for _ in post_influences])
    missing_influences = pre_influences_set - post_influences_set  # difference
    print_list(missing_influences, 'missing_influences')
    if missing_influences:
        raise MissingInfluencesError(missing_influences)
