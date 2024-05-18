from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, Indent
from smks_core.maya.pymel_tools import get_pymel_item
from smks_core.maya.shapes import PM_DEFORMABLE_TYPES

from smks_core.python.time import measure_elapsed_time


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


def get_skin_clusters(item: Transform) -> list:
    """
    Return the skinCluster deforming given item's shape in build order:
    - item at index 0 in the list is the first skinCluster in the
    deformation pile and the lowest in the shape's history.
    - item at last index in the list is the last skinCluster in the
    deformation pile and the highest in the shape's history.
    Args:
        item: item transform to get skinCluster node from.

    Returns: list of skinClusters deforming given item.

    """

    pymel_item = get_pymel_item(item)
    if not isinstance(pymel_item, PM_DEFORMABLE_TYPES):
        shapes = pymel_item.getShapes()
    else:
        shapes = [pymel_item, ]
    skin_clusters = []
    for shape in shapes:
        for history_skin_cluster in pm.listHistory(shape, type='skinCluster'):
            if history_skin_cluster not in skin_clusters:
                if shape in pm.skinCluster(history_skin_cluster, query=True,
                                           geometry=True):
                    skin_clusters.append(history_skin_cluster)

        for connection_skin_cluster in pm.listConnections(shape, s=True,
                                                          d=False,
                                                          type='skinCluster'):
            if connection_skin_cluster not in skin_clusters:
                if shape in pm.skinCluster(connection_skin_cluster, query=True,
                                           geometry=True):
                    skin_clusters.append(connection_skin_cluster)
    # LOGGER.info(f'skin_clusters: {skin_clusters}')

    skin_clusters_build_order = list(reversed(skin_clusters))
    # LOGGER.info(f'skin_clusters_build_order: {skin_clusters_build_order}')

    return skin_clusters_build_order


def get_skin_influences(skin_cluster):
    """
    :param skin_cluster: skinCluster node
    :return: influences that deform given item through a skinCluster node
    :rtype: list
    """
    return pm.skinCluster(skin_cluster, q=True, inf=True)


def get_skin_cluster(item):
    """
    Return the skinCluster deforming given item's shape.
    :param item: item transform to get skinCluster node from.
    :type item: pm.nt.Transform
    :return: skinCluster deforming given item.
    :rtype: pm.nt.SkinCluster, None
    """
    skin_clusters = get_skin_clusters(item)

    amount = len(skin_clusters)
    if skin_clusters:
        if amount > 1:
            raise IndexError('Expected only one single skin_cluster at most, '
                             f'got {amount} ({skin_clusters}).')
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
        LOGGER.warning(str(e))
        return None


def is_skin_cluster(deformer):
    return isinstance(deformer, pm.nt.SkinCluster)


def _get_skin_cluster_config_dict(source_skin_cluster, indent=0):
    ind = Indent(indent)
    config_dict = {}
    parameters = ('influence', 'obeyMaxInfluences', 'maximumInfluences')
    for key in parameters:
        LOGGER.debug(f"{ind.nt(3)}Getting the {key} parameter from "
                     f"source_skinCluster...")
        config_dict[key] = pm.skinCluster(
            source_skin_cluster, **{'query': True, key: True})

    LOGGER.debug(f"{ind.nt(4)}source_dict ({len(config_dict)}): ")
    # pprint.pprint(config_dict)
    return config_dict


def _check_geo(geo, indent=0):
    ind = Indent(indent)
    if not pm.objExists(geo):
        raise RuntimeError(f"{ind.nt()}geo '{geo}' doesn't exist")
    LOGGER.debug(f'{ind.nt(1)}source_geo: {geo}')


def _get_mirror_influences(source_influences, search, replace, indent=0):
    ind = Indent(indent)
    mirror_influences = list(source_influences)
    for i, influence in enumerate(source_influences):
        influence_parts = influence.split('_')
        for p, part in enumerate(influence_parts):
            if part == search:
                influence_parts[p] = part.replace(search, replace)
        mirror_influence = '_'.join(influence_parts)

        if pm.objExists(mirror_influence):
            LOGGER.debug(f'{ind.nt(5)}Found matching mirror influence '
                         f'that exists: {mirror_influence}')
            mirror_influences[i] = mirror_influence
    LOGGER.debug(f"{ind.nt(4)}source_influences (after mirror) "
                 f"({len(source_influences)}): ")
    return mirror_influences
