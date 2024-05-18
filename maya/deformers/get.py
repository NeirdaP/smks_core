from maya import cmds as mc
from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.deformers.skin_clusters.get.api import (
    get_skin_cluster_weights)

from smks_core.maya.deformers.skin_clusters.get.pymel import (
    get_skin_influences, is_skin_cluster, get_skin_clusters)

from smks_core.maya.deformers.weights_data import DeformerWeightsData

from smks_core.python.time import measure_elapsed_time


def get_connected_deformers(item='', deformer_type='') -> list:
    """
    Use the listConnections command to find all the deformers affecting given
    geometry.
    Args:
        item (str):
        deformer_type (str): optional. Specify a deformer type to filter.
        Default is ''.

    Returns:

    """
    intermediate_type = 'objectSet'

    if mc.objExists(item) == 0:
        mc.headsUpMessage("Error: Give, item doesn't exist. Can only find a "
                          "deformer from a given item.")
    shapes = mc.listRelatives(item, shapes=True, ni=True)

    if not shapes:
        return

    searched_items = []
    for shape in shapes:
        connections = mc.listConnections(shape, s=True, t=intermediate_type)
        if not connections:
            continue

        for connection in connections:
            sub_connections = mc.listConnections(connection, s=True,
                                                 t=deformer_type)
            if not sub_connections:
                continue
            else:

                for sub_connection in sub_connections:
                    if sub_connection not in searched_items:
                        searched_items.append(sub_connection)
    return searched_items


def check_skinnable_geometries(transforms):
    for transform in transforms:
        shapes = pm.listRelatives(transform, s=True)
        no_intermediate_shapes = pm.listRelatives(transform, s=True, ni=True)
        assert no_intermediate_shapes, (f'Expected noIntermediate shapes for '
                                        f'transform {transform}, got: '
                                        f'{no_intermediate_shapes}.')


@measure_elapsed_time
def get_history_deformers(item) -> list:
    """
    Use the listHistory command to find all the deformers affecting given
    geometry.
    Args:
        item:

    Returns:

    """
    LOGGER.info(f'item: {item}')
    shapes = item.getShapes()
    LOGGER.info(f'shapes: {shapes}')
    history = pm.listHistory(item)
    deformers = []
    for connection in history:
        LOGGER.info(f'connection: {connection}')
        connection_type = connection.type()
        if connection_type in ('skinCluster', ):
            deformers.append(connection)
        else:
            LOGGER.info(f'{connection} ({connection_type}) is not a valid '
                        f'deformer.')
    return deformers


def get_deformer_weights(item, deformer):
    raise NotImplementedError('Please implement first.')


@measure_elapsed_time
def get_serialized_skin_influences(skin_cluster):
    """
    Return a serialized (string names only), list of influences from given
    skinCluster for json export purposes.
    Args:
        skin_cluster str, pm.nt.SkinCluster: skinCluster node.

    Returns (list): list of influences names.

    """
    return [_.name() for _ in get_skin_influences(skin_cluster)]


@measure_elapsed_time
def get_deformers_weights(item):
    """
    Get serialized deformer weights for export and saving as json data.
    Args:
        item:

    Returns:

    """
    # deformers = get_history_deformers(item)  # TODO - DEBUG
    deformers = get_skin_clusters(item)
    LOGGER.info(f'deformers2: {deformers}')
    deformers_weights = []
    for deformer in deformers:
        LOGGER.info(f'Getting skin weights from deformer: {deformer}...')
        deformer_weights_dict = {
            DeformerWeightsData.NAME: deformer.nodeName(),
            DeformerWeightsData.TYPE: deformer.type()}
        if is_skin_cluster(deformer):
            influences = get_serialized_skin_influences(deformer)
            deformer_weights_dict[DeformerWeightsData.INFLUENCES] = influences
            # deformer_weights_dict[DeformerWeightsData.WEIGHTS] = (
            #     get_skin_cluster_weights_pymel(item, deformer))
            deformer_weights_dict[DeformerWeightsData.WEIGHTS] = (
                get_skin_cluster_weights(item.name(), deformer.name()))
        else:
            deformer_weights_dict[DeformerWeightsData.WEIGHTS] = (
                get_deformer_weights(item, deformer))
        deformers_weights.append(deformer_weights_dict)
    return deformers_weights


def get_single_influenced_items(items):
    """
    :param items: List of maya items
    :return: items that have only one active influence Useful to switch for a
    constraint to reduce evaluation time.
    :rtype: list
    """
    if not items:
        raise RuntimeError('No items given.')

    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        # listHistory
        history_inputs = pm.listHistory(item)
        item_skinned = False
        for history_input in history_inputs:
            if pm.objectType(history_input) == 'skinCluster':
                item_skinned = True

        if item_skinned:
            # get item skinCluster influences
            influences = pm.skinCluster(item, q=True, inf=True)

            if len(influences) == 1:
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    return single_influenced_items
