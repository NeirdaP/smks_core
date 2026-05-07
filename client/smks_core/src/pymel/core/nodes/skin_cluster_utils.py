# Maya
from __future__ import annotations

import pprint

from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform, SkinCluster, Joint

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, print_list, SPACE

# Core - Maya
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.exceptions\
    import MultipleSkinClustersError

# Core - Pymel (Safe to Import from Low Level Package)
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item

# Local Relative Imports
from .dag.shapes.constants import PM_DEFORMABLE_TYPES


def get_skin_clusters(geometry_transform: Transform) -> list[SkinCluster]:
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
    LOGGER.debug(f'geometry_transform: {geometry_transform}')
    shapes = cmds.listRelatives(str(geometry_transform), c=True, s=True,
                                noIntermediate=True)
    LOGGER.debug(f'shapes: {shapes}')

    # pre_shapes = cmds.listRelatives(str(geometry_transform), s=True)
    # print_list(pre_shapes, 'pre_shapes')
    pymel_item = get_pymel_item(geometry_transform)

    LOGGER.debug(f'pymel_item: {pymel_item} (type: {type(pymel_item)})')
    LOGGER.debug(f'PM_DEFORMABLE_TYPES: {PM_DEFORMABLE_TYPES}')
    LOGGER.debug(f'isinstance(pymel_item, PM_DEFORMABLE_TYPES): {isinstance(pymel_item, PM_DEFORMABLE_TYPES)}')

    if not isinstance(pymel_item, PM_DEFORMABLE_TYPES):
        shapes = pymel_item.getShapes()
        # print_list(shapes, 'shapes')
        rel_shapes = cmds.listRelatives(str(geometry_transform), s=True)
        # print_list(rel_shapes, 'rel_shapes')
    else:
        shapes = [pymel_item, ]
    skin_clusters = []

    # print_list(shapes, 'shapes')
    for shape in shapes:
        LOGGER.debug(f'shape: {shape}')

        shape_skin_clusters = pm.listHistory(shape, type='skinCluster')
        LOGGER.debug(f'shape_skin_clusters: {shape_skin_clusters}')
        for history_skin_cluster in shape_skin_clusters:
            LOGGER.debug(f'history_skin_cluster: {history_skin_cluster}')

            if history_skin_cluster not in skin_clusters:
                LOGGER.debug(f'{history_skin_cluster} is not in skin_clusters')
                if shape in pm.skinCluster(history_skin_cluster, query=True,
                                           geometry=True):
                    LOGGER.debug(f'Appending {history_skin_cluster} to '
                                f'skin_clusters...')
                    skin_clusters.append(history_skin_cluster)

        connection_skin_clusters = pm.listConnections(shape, s=True,
                                                          d=False,
                                                          type='skinCluster')
        LOGGER.debug(f'connection_skin_clusters: {connection_skin_clusters}')
        for connection_skin_cluster in connection_skin_clusters:
            LOGGER.debug(f'connection_skin_cluster: {connection_skin_cluster}')
            if connection_skin_cluster not in skin_clusters:
                if shape in pm.skinCluster(connection_skin_cluster, query=True,
                                           geometry=True):
                    LOGGER.debug(f'Appending {connection_skin_cluster} to '
                                f'skin_clusters...')
                    skin_clusters.append(connection_skin_cluster)
    LOGGER.debug(f'skin_clusters: {skin_clusters}')

    skin_clusters_build_order = list(reversed(skin_clusters))
    LOGGER.debug(f'skin_clusters_build_order: {skin_clusters_build_order}')

    return skin_clusters_build_order


def get_skin_cluster(item: Transform) -> SkinCluster | None:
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


def get_influence_dict(skinned_geo):
    skin_clusters = get_skin_cluster(skinned_geo)
    if not skin_clusters:
        raise RuntimeError(
            'Given geometry {} has nos skinCluster attached.'.format(
                skinned_geo))
    skin_cluster = skin_clusters[0]
    LOGGER.debug('skin_cluster: {}'.format(skin_cluster))

    vertices = pm.ls('{}.vtx[*]'.format(skinned_geo), flatten=True)
    influence_dict = {}
    cmds.progressWindow(edit=True, maxValue=len(vertices))
    for progress, vertex in enumerate(vertices):
        LOGGER.debug('{} {}'.format(SPACE, vertex))
        cmds.progressWindow(edit=True, progress=progress,
                            status=f'Getting infulence data from vertex '
                                   f'{progress}/{len(vertices)}')

        influences = pm.skinPercent(skin_cluster, vertex, transform=None,
                                    ignoreBelow=0.1, query=True)
        LOGGER.debug('{}influences:'.format(SPACE * 2))
        higher_value = 0
        stronger_influence = None
        for influence in influences:
            LOGGER.debug('{} {}'.format(SPACE * 3, influence))
            weight = pm.skinPercent(
                skin_cluster, vertex, transform=influence, query=True)
            LOGGER.debug('{} {}'.format(SPACE * 4, weight))
            if weight > higher_value:
                LOGGER.debug('{}Updating higher_value'.format(SPACE * 5))
                higher_value = weight
                LOGGER.debug('{}higher_value: {}'.format(
                    SPACE * 6, higher_value))

                LOGGER.debug(
                    '{}Updating stronger_influence'.format(SPACE * 5))
                stronger_influence = influence
                LOGGER.debug('{}stronger_influence: {}'.format(
                    SPACE * 6, stronger_influence))
        if stronger_influence not in list(influence_dict.keys()):
            influence_dict[stronger_influence] = []
        influence_dict[stronger_influence].append(vertex)

    # pprint.pprint(influence_dict)

    return influence_dict


def skin_geometry(geometry: Transform, joints: list[Joint]):
    return pm.skinCluster(geometry, joints, tsb=True)


def fix_skinnable_geometries(transforms):
    successes = []
    fails = []
    fail_messages = {}
    for transform in transforms:
        messages = []
        shapes = pm.listRelatives(transform, s=True)
        no_intermediate_shapes = pm.listRelatives(transform, s=True, ni=True)
        if not no_intermediate_shapes and len(shapes) == 1:
            shapes[0].intermediateObject.set(False)
            successes.append(transform)
            continue
        if len(shapes) != 1:
            messages.append(f'Expected 1 intermediate shape for transform '
                            f'{transform}, got: {shapes}')
        if not no_intermediate_shapes:
            messages.append(f'Expected noIntermediate shapes for '
                            f'transform {transform}, got: '
                            f'{no_intermediate_shapes}')

        fails.append(transform)
        fail_messages[transform] = messages

    pprint.pprint(fail_messages)
