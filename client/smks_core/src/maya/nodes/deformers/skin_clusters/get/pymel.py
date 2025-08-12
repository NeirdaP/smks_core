from typing import List, Tuple, Optional

from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform, SkinCluster

# Core
from smks_core.src.exceptions import NoSkinClusterError

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.english.tools import print_list


# Core - Maya
from smks_core.src.maya.enums import MayaArgs

# Core - Maya - Nodes
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.dag.shapes.constants import PM_DEFORMABLE_TYPES
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.exceptions import (
    MultipleSkinClustersError)

# Core - Pymel
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.python.object_types import check_type

from smks_core.src.python.time import measure_elapsed_time


@measure_elapsed_time
def get_skin_cluster_weights_pymel(geo_transform, skin_cluster):
    """
    DEPRECATED - Please use the:
    deformers.skin_clusters.get.api.get_skin_cluster_weights_pymel
    function instead.
    Args:
        geo_transform:
        skin_cluster:

    Returns:

    """
    vertices = pm.ls(f'{geo_transform}.vtx[*]', fl=True)
    assert vertices, (f'Expected a mesh with vertices, got: {geo_transform} '
                      f'with {len(vertices)} vertices.')
    influences = pm.skinPercent(skin_cluster, vertices[0], transform=None,
                                query=True)
    skin_cluster_weights = []
    for v, vertex in enumerate(vertices):
        weights = pm.skinPercent(skin_cluster, vertex, query=True, value=True)
        # transform_value = influence, value
        skin_cluster_weights.append(weights)

    return skin_cluster_weights


def is_skinned(item: Transform) -> bool:
    if get_skin_clusters(item) is None:
        return False
    else:
        return True


def check_skinned(item: Transform):
    """
    Args:
        item:

    Raises:
        NoSkinClusterError: if given item is not deformed by any skinCluster
        node.

    """
    if not is_skinned(item):
        raise NoSkinClusterError(f'Item \'{item}\' is not deformed by any '
                                 f'skinCluster.')


def sort_skinned_and_non_skinned_items(items: list) -> Tuple[List, List]:
    """
    Filter given items list to return only those whose shapes are directly
    deformed by a skinCluster node.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned_items = []
    non_skinned_items = []
    LOGGER.info(f'items: {items}')
    for item in items:
        if is_skinned(item):
            skinned_items.append(item)
        else:
            non_skinned_items.append(item)

    LOGGER.info(f'skinned_items: {skinned_items}')
    LOGGER.info(f'non_skinned_items: {non_skinned_items}')
    return skinned_items, non_skinned_items


def get_only_skinned_items(items) -> list:
    """
    Filter given items list to return only those who's shapes are directly
    deformed by a skinCluster node.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned, non_skinned = sort_skinned_and_non_skinned_items(items)
    return skinned


def get_skin_clusters(geometry_transform: Transform) -> List[SkinCluster]:
    """
    Return the skinCluster deforming given item's shape in build order:
    - item at index 0 in the list is the first skinCluster in the
    deformation pile and the lowest in the shape's history.
    - item at last index in the list is the last skinCluster in the
    deformation pile and the highest in the shape's history.
    Args:
        geometry_transform: transform to get skinCluster node from.

    Returns: list of skinClusters deforming given item.

    """
    LOGGER.info(f'geometry_transform: {geometry_transform}')
    shapes = cmds.listRelatives(str(geometry_transform), c=True, s=True,
                                noIntermediate=True)
    LOGGER.info(f'shapes: {shapes}')

    pre_shapes = cmds.listRelatives(str(geometry_transform), s=True)
    print_list(pre_shapes, 'pre_shapes')
    pymel_item = get_pymel_item(geometry_transform)

    LOGGER.info(f'pymel_item: {pymel_item} (type: {type(pymel_item)})')
    LOGGER.info(f'PM_DEFORMABLE_TYPES: {PM_DEFORMABLE_TYPES}')
    LOGGER.info(f'isinstance(pymel_item, PM_DEFORMABLE_TYPES): {isinstance(pymel_item, PM_DEFORMABLE_TYPES)}')

    if not isinstance(pymel_item, PM_DEFORMABLE_TYPES):
        shapes = pymel_item.getShapes()
        print_list(shapes, 'shapes')
        rel_shapes = cmds.listRelatives(str(geometry_transform), s=True)
        print_list(rel_shapes, 'rel_shapes')
    else:
        shapes = [pymel_item, ]
    skin_clusters = []

    print_list(shapes, 'shapes')
    for shape in shapes:
        LOGGER.info(f'shape: {shape}')

        shape_skin_clusters = pm.listHistory(shape, type='skinCluster')
        LOGGER.info(f'shape_skin_clusters: {shape_skin_clusters}')
        for history_skin_cluster in shape_skin_clusters:
            LOGGER.info(f'history_skin_cluster: {history_skin_cluster}')

            if history_skin_cluster not in skin_clusters:
                LOGGER.info(f'{history_skin_cluster} is not in skin_clusters')
                if shape in pm.skinCluster(history_skin_cluster, query=True,
                                           geometry=True):
                    LOGGER.info(f'Appending {history_skin_cluster} to '
                                f'skin_clusters...')
                    skin_clusters.append(history_skin_cluster)

        connection_skin_clusters = pm.listConnections(shape, s=True,
                                                          d=False,
                                                          type='skinCluster')
        LOGGER.info(f'connection_skin_clusters: {connection_skin_clusters}')
        for connection_skin_cluster in connection_skin_clusters:
            LOGGER.info(f'connection_skin_cluster: {connection_skin_cluster}')
            if connection_skin_cluster not in skin_clusters:
                if shape in pm.skinCluster(connection_skin_cluster, query=True,
                                           geometry=True):
                    LOGGER.info(f'Appending {connection_skin_cluster} to '
                                f'skin_clusters...')
                    skin_clusters.append(connection_skin_cluster)
    LOGGER.info(f'skin_clusters: {skin_clusters}')

    skin_clusters_build_order = list(reversed(skin_clusters))
    LOGGER.info(f'skin_clusters_build_order: {skin_clusters_build_order}')

    return skin_clusters_build_order


def check_skin_clusters_order(skinned_geometry: Transform,
                              skin_clusters_pre: list):
    """
    Check that both lists of skinClusters have the same size, elements and
    items order.
    Args:
        skinned_geometry: item skinned by one or more skinClusters.
        skin_clusters_pre: stored list of skinClusters.


    Raises:
        AssertionError: if both lists do not have the same size, or if all
        items are not similar in both lists.

    """
    print_list(skin_clusters_pre, 'skin_clusters_pre')
    # pre_amount = len(skin_clusters_pre)

    # skin_clusters_post = get_skin_clusters(skinned_geometry)
    # print_list(skin_clusters_post, 'skin_clusters_post')
    # post_amount = len(skin_clusters_post)
    # assert pre_amount == post_amount, (
    #     f'Expected same amount of skinCluster, got: {pre_amount}, '
    #     f'{post_amount}')
    # for i, (before, after) in enumerate(zip(skin_clusters_pre,
    #                                         skin_clusters_post)):
    #     # assert before == after, (f'Expected {before} at skinCluster order '
    #     #                          f'index: {i}, got: {after}.')
    #     LOGGER.info(f'{i}: {before} -> {after}')


def get_skin_influences(skin_cluster):
    """
    :param skin_cluster: skinCluster node
    :return: influences that deform given item through a skinCluster node
    :rtype: list
    """
    return pm.skinCluster(skin_cluster, q=True, inf=True)


def get_skin_cluster(item: Transform) -> Optional[SkinCluster]:
    """
    Return the skinCluster deforming given item's shape.
    Args:
        item: item transform to get skinCluster node from.

    Returns:
        skinCluster node deforming given item.
    Raises:
        MultipleSkinClustersError: if item is deformed by more than one
        skinCluster node.
    """
    skin_clusters = get_skin_clusters(item)

    amount = len(skin_clusters)
    if skin_clusters:
        if amount > 1:
            raise MultipleSkinClustersError(item, skin_clusters)
        return skin_clusters[0]
    else:
        LOGGER.info(f'Found {amount} skinCluster deforming {item} shapes.')
        return None


def get_existing_skin_cluster(skin_cluster_name: str, item: Transform, i: int):
    assert skin_cluster_name, (f'Expected a skin_cluster_name, got: '
                               f'{skin_cluster_name}')

    skin_clusters = get_skin_clusters(item)
    try:
        skin_cluster = skin_clusters[i]
        if skin_cluster.name() != skin_cluster_name:
            pm.rename(skin_cluster, skin_cluster_name)
        return skin_cluster
    except IndexError as e:
        return None


def is_skin_cluster(deformer):
    return isinstance(deformer, pm.nt.SkinCluster)


def get_skin_cluster_config_dict(source_skin_cluster: SkinCluster,
                                 mirror: MirrorTuple=None) -> dict:
    check_type(source_skin_cluster, SkinCluster, 'source_skin_cluster')
    if mirror:
        check_type(mirror, MirrorTuple, 'MirrorTuple')
    config_dict = {}
    parameters = (SkinClusterArg.INFLUENCE,
                  SkinClusterArg.OBEY_MAX_INFLUENCES,
                  SkinClusterArg.MAXIMUM_INFLUENCES)
    for key in parameters:
        LOGGER.debug(f"Getting the {key} parameter from source_skinCluster...")
        kwargs = {MayaArgs.QUERY: True, key: True}
        config_dict[key] = pm.skinCluster(source_skin_cluster, **kwargs)

    LOGGER.debug(f"source_dict ({len(config_dict)}): ")
    # pprint.pprint(config_dict)

    source_influences = config_dict.pop(SkinClusterArg.INFLUENCE)
    if mirror:
        source_influences = get_mirror_influences(source_influences, mirror)
    config_dict[SkinClusterArg.INFLUENCE] = source_influences

    return config_dict


def _get_mirror_influence(influence: Transform,
                          mirror: MirrorTuple) -> Transform:
    """
    Look for a mirror influence using the search and replace attributes of
    the mirror namedTuple.
    Args:
        influence: influence to look a mirror influence for.
        mirror: namedTuple with search and replace attributes.

    Returns:
        mirror_influence if any exists, or influence.

    """
    influence_parts = influence.split('_')
    for p, part in enumerate(influence_parts):
        if part == mirror.search:
            influence_parts[p] = part.replace(mirror.search, mirror.replace)
    mirror_influence = '_'.join(influence_parts)

    if not pm.objExists(mirror_influence):
        LOGGER.debug(f'Unable to find a mirror influence from: {influence} '
                     f'with search and replace settings: {mirror.search}, '
                     f'{mirror.replace}.')
        return influence
    return pm.PyNode(mirror_influence)


def get_mirror_influences(source_influences: list,
                          mirror: MirrorTuple) -> list:
    """
    Args:
        source_influences:
        mirror: search and replace namedTuple

    Returns:
        list of influences similar to source_influences with replaced
        mirror_influences when any exists.
    """
    return [_get_mirror_influence(_, mirror) for _ in source_influences]


def get_max_influences(skin_cluster: SkinCluster) -> int:
    return pm.skinCluster(skin_cluster, query=True, maximumInfluences=True)
