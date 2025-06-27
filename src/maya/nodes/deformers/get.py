from typing import List, Tuple

from maya import cmds as mc, cmds
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.get.api import (
    get_skin_cluster_weights)

from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_influences, is_skin_cluster, get_skin_clusters)

from smks_core.src.maya.nodes.deformers.weights_data import DeformerData

from smks_core.src.python.time import measure_elapsed_time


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
        no_intermediate_shapes = pm.listRelatives(transform, s=True,
                                                  ni=True)
        assert no_intermediate_shapes, (f'Expected noIntermediate shapes for '
                                        f'transform {transform}, got: '
                                        f'{no_intermediate_shapes}.')


# def get_history_deformers(item: Transform) -> list:
#     """
#     Use the listHistory command to find all the deformers affecting given
#     geometry.
#     Args:
#         item:
#
#     Returns:
#
#     """
#     shapes = item.getShapes()
#     history = pm.listHistory(item)
#     deformers = []
#     for connection in history:
#         connection_type = connection.type()
#         if connection_type in ('skinCluster', ):
#             deformers.append(connection)
#         else:
#             LOGGER.warning(f'{connection} ({connection_type}) is not a valid '
#                         f'deformer.')
#     return deformers

@measure_elapsed_time
def get_history_deformers(geometry_transform: str):
    # Get history, filter to deformers
    history = cmds.listHistory(geometry_transform, pruneDagObjects=True) or []

    # Filter known deformers (could be extended)
    deformers = cmds.ls(history,
                        type=['skinCluster', 'blendShape', 'ffd', 'cluster',
                              'nonLinear', 'wire', 'sculpt', 'wrap',
                              'deltaMush'])
    return deformers or []


def get_deformer_weights(item, deformer):
    raise NotImplementedError('Please implement first.')


def get_serialized_skin_influences(skin_cluster):
    """
    Return a serialized (string names only), list of influences from given
    skinCluster for json export purposes.
    Args:
        skin_cluster str, pm.nt.SkinCluster: skinCluster node.

    Returns (list): list of influences names.

    """
    influence_names = [_.name() for _ in get_skin_influences(skin_cluster)]
    # influence_names.sort()  # messing around with weights order
    return influence_names


def get_deformers_weights(item):
    """
    Get serialized deformer weights for export and saving as json data.
    Args:
        item:

    Returns:

    """
    # deformers = get_history_deformers(item)  # TODO - DEBUG
    deformers = get_skin_clusters(item)
    deformers_weights = []
    for deformer in deformers:
        weights_data = DeformerData()
        weights_data.name = deformer.nodeName()
        weights_data.type = deformer.type()
        if is_skin_cluster(deformer):
            weights_data.influences = get_serialized_skin_influences(deformer)
            weights_data.weights = get_skin_cluster_weights(str(item),
                                                            str(deformer))
        else:
            weights_data.weights = get_deformer_weights(item, deformer)
        deformers_weights.append(weights_data.dict)
    return deformers_weights


def get_single_influenced_items(
        items: List[PyNode]) -> List[Tuple[PyNode, List[pm.nt.Joint]]]:
    """
    Args:
        items: List of maya items

    Returns:
        items that have only one active influence Useful to switch for a
        constraint to reduce evaluation time.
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
