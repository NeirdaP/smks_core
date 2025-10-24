from typing import List

from maya import cmds as mc
from pymel import core as pm
from pymel.core.nodetypes import SkinCluster, Transform

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_max_influences)
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.smks_utils.python.dicts import print_dict
from smks_core.src.smks_utils.python.time import measure_elapsed_time


def add_influences_to_skin_cluster(skin_cluster: SkinCluster,
                                   influences: List[Transform]):
    LOGGER.info(f'Adding missing influences to skinCluster: {skin_cluster}...')
    for influence in influences:
        pm.skinCluster(skin_cluster, edit=True, addInfluence=influence,
                       dropoffRate=4, lockWeights=True, weight=0)
        pm.skinCluster(skin_cluster, edit=True, influence=influence,
                       lockWeights=False)


@measure_elapsed_time
def set_skin_cluster_weights_pymel(item: object, influences: list,
                                   vertices_weights: list,
                                   skin_cluster: object):
    """

    Args:
        item (pm.nt.Transform): item that the skinCluster deforms
        influences (list):
        vertices_weights (list): list of vertices weights (based on
        influences indices)
        tuples.
        skin_cluster (pm.nt.SkinCluster):

    Returns:

    """
    def get_status(progress):
        return (f'Setting skin weights\nitem: {item}\nskinCluster: '
                f'{skin_cluster}\nvertex: {progress}')

    mc.progressWindow(title=f'Setting Skin Cluster Weights...',
                      progress=0, status=get_status(0),
                      maxValue=len(vertices_weights), isInterruptable=False)
    item = get_pymel_item(item)
    shape = item.getShape(noIntermediate=True)
    for v, vertex_weights in enumerate(vertices_weights):
        if not vertex_weights:
            continue
        mc.progressWindow(edit=True, progress=v, status=get_status(v))
        assert v >= 0,f'Expected vertex index, got: {v}'
        vertex = shape.vtx[v]
        transform_values = [(i, w) for w, i in zip(vertex_weights, influences)]
        pm.skinPercent(skin_cluster, vertex, transformValue=transform_values)
    normalize_weights(item, skin_cluster)
    mc.progressWindow(endProgress=True)


def set_unique_skin_cluster_weights(basename, skin_cluster, ext, method, remap,
                                    directory_path):
    """
    Sets the skin cluster weights using deformersWeights command.
    WARNING: Only supports a single skinClusters deforming a geometry.
    Args:
        basename:
        skin_cluster:
        ext:
        method:
        remap:
        directory_path:

    Returns:

    """
    return pm.deformerWeights(basename, im=True, deformer=skin_cluster,
                              format=ext.upper(), method=method,
                              remap=remap, path=directory_path)


def normalize_weights(geo, skin_cluster):
    """
    Normalize skin weights on given geometry and skinCluster
    """
    current_selection = pm.ls(sl=True)
    pm.select(geo, replace=True)
    LOGGER.info(
        'normalizing weights on geo: \'{}\' (skinCluster: \'{}\')'.format(
            geo, skin_cluster))
    try:
        pm.skinPercent(skin_cluster, normalize=True)
    except RuntimeError as e:
        LOGGER.warning(str(e))
    finally:
        pm.select(current_selection, r=True)


def set_skin_weights_on_curve_by_distance(nurbs_curve, joint_list,
                                          max_influences=2):
    # Iterate over each point on the curve
    for i in range(nurbs_curve.numCVs()):
        # Get the world space position of the current point
        cv_position = pm.pointPosition(nurbs_curve.cv[i], world=True)

        # Calculate distances to each joint
        distances = [(joint, (cv_position - joint.getTranslation(
            space='world')).length()) for joint in joint_list]

        # Sort distances and get the closest joints (up to max_influences)
        sorted_distances = sorted(distances, key=lambda x: x[1])[
                           :max_influences]

        # Normalize distances to create weight values
        total_distance = sum(distance[1] for distance in sorted_distances)
        weights = [(joint, 1.0 - distance / total_distance) for
                   joint, distance in sorted_distances]

        # Set skin weights for the current point on the curve
        # [('joint1', 0.2), ('joint3', 0.8)]
        print(f'weights: {weights}')
        pm.skinPercent('skinCluster1', nurbs_curve.cv[i],
                       transformValue=weights)


def _set_max_influences(skin_cluster: SkinCluster, max_influences):
    LOGGER.debug(f"Setting {skin_cluster} max influences to: {max_influences}")
    pm.skinCluster(skin_cluster, edit=True,
                   maximumInfluences=max_influences)


def _update_max_influence(skin_cluster: SkinCluster,
                          target_max_influences: list):
    """
    Update skin_cluster's max influences if needed.
    Args:
        skin_cluster:
        target_max_influences:

    Returns:

    """
    max_influences = get_max_influences(skin_cluster)
    if target_max_influences > max_influences:
        _set_max_influences(skin_cluster, target_max_influences)


def _update_max_influences_from_config_dict(skin_cluster: SkinCluster,
                                            config_dict: dict):
    """
    Get the obeyMaxInfluences and maximumInfluences from config dict,
    and update skin_cluster accordingly.
    Args:
        skin_cluster:
        config_dict:
    """
    obey_max_influences = config_dict.get(
            SkinClusterArg.OBEY_MAX_INFLUENCES, False)
    if obey_max_influences:
        target_max_influences = config_dict.get(
                SkinClusterArg.MAXIMUM_INFLUENCES, 0)
        _update_max_influence(skin_cluster, target_max_influences)


def _add_missing_influences(skin_cluster, required_influences):
    current_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    if not required_influences:
        raise ValueError(f'Expected required_influences, got: '
                         f'{required_influences}')
    for required_influence in required_influences:
        if required_influence not in current_influences:
            pm.skinCluster(skin_cluster, edit=True, lockWeights=True,
                           weight=0, addInfluence=required_influence)


def update_dest_skin_cluster(skin_cluster, config_dict):
    """
    Add missing influences from config_dict to given skin_cluster and update
    maxInfluence attribute.
    Args:
        skin_cluster:
        config_dict:

    Returns:

    """
    print_dict(config_dict, 'config_dict')
    _add_missing_influences(skin_cluster,
                            config_dict[SkinClusterArg.INFLUENCE])
    _update_max_influences_from_config_dict(skin_cluster, config_dict)
