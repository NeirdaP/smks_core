"""Skin Module."""
import logging
import maya.cmds as mc
from smks_core.utils.maya import decorators, lib
import time


SPACE = ' ' * 4


def get_relatedSkinClusters(source_input, seeked_deformer_type='skinCluster'):
    """Get skinCluster from a geometry transform."""
    logger = logging.getLogger("smks_core.maya")

    if mc.objExists(source_input) == 0:
        message = (
            "source_input '{}{}' doesn't exist".format(SPACE, source_input))
        logger.error(message)
        raise RuntimeError(message)

    logger.debug('source_input: {}'.format(source_input))

    # Get Shapes --------------------------------------------------------------
    logger.debug("{}Identifying source_geo from source_input...".format(SPACE))
    source_geo = ''
    name_parts = source_input.split('.')
    if len(name_parts) > 1:
        source_geo = str(name_parts[0])
    else:
        source_geo = str(source_input)
    logger.debug("{}source_geo: {}".format(SPACE * 2, source_geo))

    logger.debug("{}Identifying object_type...".format(SPACE))
    object_type = mc.objectType(source_geo)

    logger.debug("{}Identifying shapes from source_input...".format(SPACE))
    shapes = []
    skinnable_types = list(lib.DEFORMABLE_TYPES)
    skinnable_types.append('fosterParent')
    if object_type in skinnable_types:
        shapes.append([0])
    elif object_type in ('transform', 'fosterParent'):
        logger.debug("{}Listing shapes...".format(SPACE))
        shapes = mc.listRelatives(
            source_geo, shapes=True, fullPath=True)
        if not shapes:
            message = (
                "Item '{}' has no shape!".format(source_geo))
            logger.error(message)
            raise RuntimeError(message)
    else:
        message = ("Unrecognized objectType '{}'".format(object_type))
        logger.error(message)
        raise TypeError(message)

    logger.debug("{}shapes:".format(SPACE))
    for shape in shapes:
        logger.debug("{}- {}".format(SPACE * 2, shape))
    # -------------------------------------------------------------------------

    # Searching for related skin Cluster --------------------------------------
    logger.debug(
        "{}Getting related skinCluster from each shape...".format(SPACE))

    skinClusters = []
    for shape in shapes:
        logger.debug("{}- shape: {}".format(SPACE * 2, shape))

        logger.debug("{}listing shape's connections...".format(SPACE * 3))

        connections = mc.listConnections(shape)
        if not connections:
            logger.debug("{}No connections.".format(SPACE * 4))
            continue

        logger.debug("{}connections:".format(SPACE * 4))
        for connection in connections:
            connectedObjectType = mc.objectType(connection)

            logger.debug(
                "{}- {} (type: {})"
                .format(SPACE * 5, connection, connectedObjectType))

            if connectedObjectType == 'objectSet':
                logger.debug(
                    "{}objectSet type detected! Listing sub_connections..."
                    .format(SPACE * 6))

                sub_connections = mc.listConnections(connection)
                if not sub_connections:
                    logger.debug("{}No sub_connections.".format(SPACE * 7))
                    continue

                logger.debug("{}sub_connections:".format(SPACE * 7))
                for sub_connection in sub_connections:
                    connectedSubObjectType = mc.objectType(
                        sub_connection)
                    logger.debug(
                        "{}- {} (type: {})"
                        .format(
                            SPACE * 8, sub_connection, connectedSubObjectType))
                    if connectedSubObjectType == seeked_deformer_type:
                        logger.debug(
                            "{}connectedSubObject of seeked_deformer_type ({})"
                            " detected!"
                            .format(SPACE * 8, seeked_deformer_type))
                        if sub_connection not in skinClusters:
                            logger.debug(
                                "{}Adding '{}' to the skinClusters list..."
                                .format(SPACE * 9, sub_connection))
                            skinClusters.append(sub_connection)
                        else:
                            logger.debug(
                                "{}connectedSubObjectType has already "
                                "been added to the skinClusters list."
                                .format(SPACE * 9, SPACE))
    return skinClusters


def get_single_influenced_items(items):
    """Get Single Skin Influenced Items Usefull to switch for a constraint."""
    logger = logging.getLogger("smks_core.maya")

    if not items:
        raise RuntimeError('No items given.')

    logger.debug('items:')
    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        logger.debug('{}- {}'.format(SPACE, item))

        # listHistory
        history_inputs = mc.listHistory(item)
        item_skinned = False
        for history_input in history_inputs:
            if mc.objectType(history_input) == 'skinCluster':
                item_skinned = True

        if item_skinned:
            # get item skinCluster influences
            influences = mc.skinCluster(item, q=True, inf=True)

            if len(influences) == 1:
                logger.debug(
                    "{}item '{}' has only one influence".format(
                        SPACE * 2, item))
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    # Print result
    logger.info(
        'Found {} items with single influence:'.format(
            len(single_influenced_items)))
    for item, influence in single_influenced_items:
        logger.info('{}- {}'.format(SPACE, item))

    if not_skinned_items:
        logger.info(
            'Found {} items without any skinCluster:'.format(
                len(not_skinned_items)))
        for item in not_skinned_items:
            logger.info('{}- {}'.format(SPACE, item))

    return single_influenced_items


def get_skin_data(raw_item):
    """Get Skin Data from a skinned object."""
    start = time.time()
    logging.info('start: {}'.format(start))

    # ProgressWindow
    mc.progressWindow(
        title='Getting Skin Data...', progress=0,
        status='Gathering informations from item...', maxValue=100,
        isInterruptable=True)

    logging.debug('raw_item: {}'.format(raw_item))
    item = raw_item.split('|')[-1]
    # item = raw_item.split(':')[-1]

    logging.debug('item: {}'.format(item))

    # get vertices
    logging.debug('Listing flatten vertices...')
    print type(False)
    vertices = mc.ls('{}.vtx[*]'.format(item), flatten=1)
    logging.debug('vertices: {}'.format(vertices))

    # ProgressWindow
    maximum = len(vertices)
    mc.progressWindow(edit=True, maxValue=maximum)

    # get skinCluster
    skin_clusters = get_relatedSkinClusters(item)
    if len(skin_clusters) > 1:
        raise RuntimeError('More than one skinCluster found.')
    skin_cluster = skin_clusters[0]
    logging.debug('skin_cluster: {}'.format(skin_cluster))

    # get_influences
    influences = mc.skinCluster(skin_cluster, query=True, inf=True)
    logging.debug('influences: {}'.format(influences))

    max_influences = mc.skinCluster(skin_cluster, query=True, mi=True)
    logging.debug('max_influences: {}'.format(max_influences))

    skin_dict = {}
    weights = []

    for v_index, vertex in enumerate(vertices):
        if mc.progressWindow(query=True, isCancelled=True):
            raise RuntimeError('Cancelled')
        logging.debug('{}vertex [{}]: {}'.format(SPACE, vertex, v_index))

        predicted_vertex = '{}.vtx[{}]'.format(item, v_index)
        logging.debug('{}predicted_vertex: {}'.format(SPACE, predicted_vertex))
        if vertex != predicted_vertex:
            raise RuntimeError('Unable to predict vertex name')

        vertex_dict = {}
        # query influences
        for i, influence in enumerate(influences):
            weight = mc.skinPercent(
                skin_cluster, vertex, transform=influence, query=True)
            if weight:
                logging.debug('{}influence: {}'.format(SPACE * 2, influence))
                logging.debug('{}weight: {}'.format(SPACE * 3, weight))
                vertex_dict[i] = weight
        weights.append(vertex_dict)
        logging.debug('setting vertex {}'.format(i))
        mc.progressWindow(
            edit=True, progress=v_index, status='Vertex {}/{}'
            .format(v_index, maximum))

    skin_dict['weights'] = weights
    skin_dict['influences'] = influences
    skin_dict['max_influences'] = max_influences

    end = time.time()
    logging.info('end: {}'.format(end))
    delta = end - start
    logging.info(
        "Executed function 'set_skin_data' in {} second{}.".format(
            delta, 's' * (delta >= 2)))
    mc.progressWindow(endProgress=1)

    return skin_dict


@decorators.undoable
def set_skin_data(item, skin_dict, ignore_missing=True):
    """Apply Dict."""
    if not mc.objExists(item):
        raise NameError('item {} does not exist'.format(item))

    start = time.time()
    logging.info('start: {}'.format(start))

    logging.debug('item: {}'.format(item))

    # logging.debug('{0}skin_dict{0}'.format(' ' * 80))
    # pprint.pprint(skin_dict)
    influences = skin_dict.get('influences')
    weights = skin_dict.get('weights')

    # create skinCluster
    max_influences = skin_dict.get('max_influences', 5)
    omi = False
    if max_influences:
        omi = True

    logging.debug('influences: {}'.format(influences))
    logging.debug('weights: {}'.format(weights))
    logging.debug('max_influences: {}'.format(max_influences))
    logging.debug('omi: {}'.format(omi))

    if ignore_missing:
        existing_influences = []
        logging.debug('{}Looking for missing influences...'.format(SPACE))
        for inf in influences:
            if mc.objExists(inf):
                existing_influences.append(inf)
        if not existing_influences:
            raise RuntimeError(
                'All {} influences from skin data seem to be missing'.format(
                    len(influences)))
    else:
        existing_influences = list(influences)

    logging.debug('{}Setting newSkinCluster node...'.format(SPACE))
    skin_cluster = mc.skinCluster(
        item, existing_influences,
        tsb=True, maximumInfluences=max_influences, obeyMaxInfluences=omi)[0]
    logging.debug('{}skin_cluster: {}'.format(SPACE * 2, skin_cluster))

    logging.debug('{}Setting vertices weights...'.format(SPACE))
    maximum = len(weights)

    progress = 0
    mc.progressWindow(
        title='Setting Skin...',
        progress=progress,
        status='Vertex {}/{}'.format(0, maximum),
        isInterruptable=True,
        maxValue=maximum)

    for i, vertex_weights in enumerate(weights):
        # Check if the dialog has been cancelled
        if mc.progressWindow(query=True, isCancelled=True):
            raise RuntimeError('Cancelled')

        mc.progressWindow(
            edit=True, progress=i, status='Vertex: {}/{}'.format(i, maximum))
        vertex = '{}.vtx[{}]'.format(item, i)
        logging.debug('{}- vertex: {}'.format(SPACE * 2, vertex))
        weights_list = []
        logging.debug('{}Getting vertex weights_list...'.format(SPACE * 3))
        for inf_index, weight_value in vertex_weights.iteritems():
            influence = influences[inf_index]
            if influence in existing_influences:
                weights_list.append((influence, weight_value))
        logging.debug('{}weights_list: {}'.format(SPACE * 4, weights_list))

        logging.debug('{}Setting skinPercent...'.format(SPACE * 3))
        mc.skinPercent(
            skin_cluster, vertex, transformValue=weights_list,
            zeroRemainingInfluences=True, normalize=True)

    end = time.time()
    logging.info('end: {}'.format(end))
    delta = end - start
    logging.info(
        "Executed function 'set_skin_data' in {} second{}.".format(
            delta, 's' * (delta >= 2)))

    mc.progressWindow(endProgress=1)
