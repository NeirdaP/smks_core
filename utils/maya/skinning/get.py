import pymel.core as pm
from maya import cmds as mc
from smks_core.logging import LOGGER
from ..xforms import TRANSFORM_TYPES, PM_TRANSFORM_TYPES
from ..pymel_tools import get_pymel_item
import time
from ..shapes import DEFORMABLE_TYPES, PM_DEFORMABLE_TYPES
from ..pymel_tools import get_pm_types
from ...python.decorators import measure_elapsed_time

TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)
SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')
PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + list(PM_SKIN_SOURCE_TYPES)


def get_skin_influences(skin_cluster):
    """
    :param skin_cluster: skinCluster node
    :return: influences that deform given item through a skinCluster node
    :rtype: list
    """
    return pm.skinCluster(skin_cluster, q=True, inf=True)


def get_serialized_skin_influences(skin_cluster):
    """
    Return a serialized (string names only), list of influences from given
    skinCluster for json export purposes.
    Args:
        skin_cluster str, pm.nt.SkinCluster: skinCluster node.

    Returns (list): list of influences names.

    """
    return [_.name() for _ in get_skin_influences(skin_cluster)]


def get_shapes(item):
    """
    :param item: Pymel Maya item (pm.PyNode)
    :return: list of shapes
    :rtype: list
    """
    shapes = []
    if type(item) in TRANSFORM_TYPES:
        shapes = item.getShapes()
    elif type(item) in SKIN_SOURCE_TYPES:
        shapes.append(item)
    return shapes


# def get_skin_cluster(item, sought_deformer_type=pm.nodetypes.SkinCluster):
#     """
#     :param item: skinned geometry
#     :param sought_deformer_type: string of deformer type (Optional)
#     :return: skinCluster node that deforms given item.
#     """
#     LOGGER.info('item: {}'.format(item))
#     if not pm.objExists(item):
#         raise RuntimeError("{}item '{}' doesn't exist".format(SPACE, item))
#
#     item = get_pymel_item(item)
#
#     valid = TRANSFORM_TYPES + SKIN_SOURCE_TYPES
#     LOGGER.debug('valid: {}'.format(valid))
#     if type(item) not in valid:
#         raise TypeError(
#             'Expected item of type {}, got {}.'.format(valid, type(item)))
#
#     LOGGER.info('item: {} (type: {})'.format(item, type(item)))
#
#     # Get Shapes --------------------------------------------------------------
#     shapes = get_shapes(item)
#
#     # -------------------------------------------------------------------------
#
#     # Searching for related skin Cluster --------------------------------------
#     LOGGER.info(
#         "{}Getting related sought_deformer_type {} from each shape...".format(
#             SPACE, sought_deformer_type))
#
#     skin_clusters = []
#     for shape in shapes:
#         LOGGER.info("{}- shape: {}".format(SPACE * 2, shape))
#
#         LOGGER.info("{}listing shape's connections...".format(SPACE * 3))
#
#         connections = pm.listConnections(shape)
#         if not connections:
#             LOGGER.info("{}No connections.".format(SPACE * 4))
#             continue
#
#         LOGGER.info("{}connections:".format(SPACE * 4))
#         for connection in connections:
#             connected_object_type = pm.objectType(connection)
#
#             LOGGER.info("{}- {} (type: {})".format(
#                 SPACE * 5, connection, connected_object_type))
#
#             if isinstance(connection, sought_deformer_type):
#                 LOGGER.info(
#                     "{}connection of sought_deformer_type ({}) detected!"
#                     .format(SPACE * 6, sought_deformer_type))
#                 if connection not in skin_clusters:
#                     LOGGER.info(
#                         "{}Adding '{}' to the skin_clusters list...".format(
#                             SPACE * 7, connection))
#                     skin_clusters.append(connection)
#                     return connection
#
#             if isinstance(connection, pm.nodetypes.ObjectSet):
#                 LOGGER.info(
#                     "{}objectSet type detected! Listing sub_connections..."
#                     .format(SPACE * 6))
#
#                 sub_connections = pm.listConnections(connection)
#                 if not sub_connections:
#                     LOGGER.info("{}No sub_connections.".format(SPACE * 7))
#                     continue
#
#                 if isinstance(connection, pm.nodetypes.ShadingEngine):
#                     LOGGER.info("{}connection is a ShadingEngine.".format(
#                         SPACE * 7))
#                     continue
#                 LOGGER.info("{}sub_connections:".format(SPACE * 7))
#                 for sub_connection in sub_connections:
#                     # connected_sub_object_type = pm.objectType(
#                     #     sub_connection)
#                     # connected_sub_object_type = sub_connection.type()
#                     # LOGGER.info("{}- {} (type: {})".format(
#                     #     SPACE * 8, sub_connection, connected_sub_object_type))
#                     LOGGER.info('sub_connection: {}'.format(sub_connection))
#                     LOGGER.info('type(sub_connection): {}'.format(
#                         type(sub_connection)))
#
#                     if isinstance(sub_connection, sought_deformer_type):
#                         LOGGER.info(
#                             "{}sub_connection of sought_deformer_type ({})"
#                             " detected!"
#                             .format(SPACE * 8, sought_deformer_type))
#                         if sub_connection not in skin_clusters:
#                             LOGGER.info(
#                                 "{}Adding '{}' to the skin_clusters list..."
#                                 .format(SPACE * 9, sub_connection))
#                             skin_clusters.append(sub_connection)
#                         else:
#                             LOGGER.info(
#                                 "{}connectedSubObjectType has already "
#                                 "been added to the skin_clusters list."
#                                 .format(SPACE * 9, SPACE))
#                     else:
#                         LOGGER.info(
#                             "{}connected_sub_object_type is not an instance "
#                             "of sought_deformer_type ({})".format(
#                                 SPACE * 8, sought_deformer_type))
#     if not skin_clusters:
#         LOGGER.warning(
#             'No skin cluster could be found from given item \'{}\''.format(
#                 item))
#         return None
#     if len(skin_clusters) > 1:
#         raise IndexError(
#             'More than one skinCluster has been found on item \'{}\''.format(
#                 item))
#     return skin_clusters[0]

# def get_skin_cluster(item):
#     """
#     Return the skinCluster deforming given item's shape.
#     :param item: item transform to get skinCluster node from.
#     :type item: pm.nt.Transform
#     :return: skinCluster deforming given item.
#     :rtype: pm.nt.SkinCluster, None
#     """
#     import logging
#     LOGGER.setLevel(logging.DEBUG)
#     inputs = pm.listHistory(item)
#     skin_clusters = []
#     for _input in inputs:
#         if isinstance(_input, pm.nodetypes.SkinCluster):
#             LOGGER.debug(f'input: {_input} ({type(_input)})')
#             skin_clusters.append(_input)
#     # if len(skin_clusters) > 1:
#     #     raise IndexError('Expected one skinCluster, got {}.'.format(
#     #         len(skin_clusters)))
#     skin_cluster = skin_clusters[0] if skin_clusters else None
#     LOGGER.debug(f'skin_cluster: {skin_cluster}')
#     LOGGER.setLevel(logging.INFO)
#     return skin_cluster


def get_skin_clusters(item):
    """
    Return the skinCluster deforming given item's shape.
    :param item: item transform to get skinCluster node from.
    :type item: pm.nt.Transform
    :return: skinCluster deforming given item.
    :rtype: pm.nt.SkinCluster, None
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
    LOGGER.info(f'returning skin_clusters: {skin_clusters}')
    return skin_clusters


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


def get_skin_data(raw_item):
    """
    :param raw_item: maya item name (can be a long name)
    :return: Get Skin Data from a skinned object.
    :rtype: dict
    """
    start = time.time()

    # ProgressWindow
    mc.progressWindow(
        title='Getting Skin Data...', progress=0,
        status='Gathering information from item...', maxValue=100,
        isInterruptable=True)

    item = raw_item.split('|')[-1]
    # item = raw_item.split(':')[-1]

    # get vertices
    vertices = mc.ls(f'{item}.vtx[*]', flatten=1)

    # ProgressWindow
    maximum = len(vertices)
    mc.progressWindow(edit=True, maxValue=maximum)

    # get skinCluster
    skin_clusters = get_skin_cluster(item)
    if len(skin_clusters) > 1:
        raise RuntimeError('More than one skinCluster found.')
    skin_cluster = skin_clusters[0]

    # get_influences
    influences = mc.skinCluster(skin_cluster, query=True, inf=True)
    max_influences = mc.skinCluster(skin_cluster, query=True, mi=True)

    skin_dict = {}
    weights = []

    for v_index, vertex in enumerate(vertices):
        if mc.progressWindow(query=True, isCancelled=True):
            raise RuntimeError('Cancelled')

        predicted_vertex = '{}.vtx[{}]'.format(item, v_index)
        if vertex != predicted_vertex:
            raise RuntimeError('Unable to predict vertex name')

        vertex_dict = {}
        # query influences
        for i, influence in enumerate(influences):
            weight = mc.skinPercent(
                skin_cluster, vertex, transform=influence, query=True)
            if weight:
                vertex_dict[i] = weight
        weights.append(vertex_dict)
        mc.progressWindow(edit=True, progress=v_index,
                          status=f'Vertex {v_index}/{maximum}')

    skin_dict['weights'] = weights
    skin_dict['influences'] = influences
    skin_dict['max_influences'] = max_influences

    end = time.time()
    delta = end - start
    mc.progressWindow(endProgress=1)

    return skin_dict


def get_skin_influences_from_skin_dict(skin_dict):
    return skin_dict.get('influences')


def get_skin_weights_from_skin_dict(skin_dict):
    return skin_dict.get('weights')


def get_max_influences_weights_from_skin_dict(skin_dict):
    return skin_dict.get('max_influences', 5)


def get_skin_cluster_weights(geo_transform, skin_cluster):
    vertices = pm.ls(f'{geo_transform}.vtx[*]', fl=True)
    assert vertices, (f'Expected a mesh with vertices, got: {geo_transform} '
                      f'with {len(vertices)} vertices.')
    skin_cluster_weights = []
    for v, vertex in enumerate(vertices):
        influences = pm.skinPercent(skin_cluster, vertex, transform=None,
                                   query=True)
        for influence in influences:
            value = pm.skinPercent(skin_cluster, vertex, transform=influence,
                                  query=True)
            transform_value = influence, value
            skin_cluster_weights.append((v, transform_value))
    return skin_cluster_weights
