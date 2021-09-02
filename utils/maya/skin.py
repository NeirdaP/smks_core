"""Skin Module."""
import logging
import time
from maya import cmds as mc
from maya import mel
import pymel.core as pm
from smks_core.utils.maya import decorators, lib


SPACE = ' ' * 4

TRANSFORM_TYPES = list(lib.TRANSFORM_TYPES) + list(lib.PM_TRANSFORM_TYPES)
SKIN_SOURCE_TYPES = list(lib.SKIN_SOURCE_TYPES) + \
    list(lib.PM_SKIN_SOURCE_TYPES)


def get_skin_influences(item):
    """
    :param item: Maya item
    :return: influences that deform given item through a skinCluster node
    :rtype: list
    """
    return pm.skinCluster(item, q=True, inf=True)


def get_shapes(item):
    """
    :param item: Pymel Maya item (pm.PyNode)
    :return: list of shapes
    :rtype: list
    """
    logging.info("{}Identifying shapes from item...".format(
        SPACE))
    shapes = []
    if type(item) in TRANSFORM_TYPES:
        shapes = item.getShapes()
    elif type(item) in SKIN_SOURCE_TYPES:
        shapes.append(item)

    logging.info("{}shapes:".format(SPACE))
    for shape in shapes:
        logging.info("{}- {} ({})".format(SPACE * 2, shape, type(shape)))

    return shapes


def get_skin_cluster(source_input, seeked_deformer_type='skinCluster'):
    """
    :param source_input: skinned geometry
    :param seeked_deformer_type: string of deformer type (Optionnal)
    :return: skinCluster that deforms given source_input.
    """
    if not pm.objExists(source_input):
        raise RuntimeError("source_input '{}{}' doesn't exist".format(
            SPACE, source_input))

    if type(source_input) in (str, unicode):
        source_input = pm.PyNode(source_input)

    valid = TRANSFORM_TYPES + SKIN_SOURCE_TYPES
    logging.info('valid: {}'.format(valid))
    if type(source_input) not in valid:
        raise RuntimeError(
            'Expected a single type source_input, got type: {}'.format(
                type(source_input)))

    logging.info('source_input: {} (type: {})'.format(
        source_input, type(source_input)))

    # Get Shapes --------------------------------------------------------------
    shapes = get_shapes(source_input)

    # -------------------------------------------------------------------------

    # Searching for related skin Cluster --------------------------------------
    logging.info(
        "{}Getting related skinCluster from each shape...".format(SPACE))

    skinClusters = []
    for shape in shapes:
        logging.info("{}- shape: {}".format(SPACE * 2, shape))

        logging.info("{}listing shape's connections...".format(SPACE * 3))

        connections = pm.listConnections(shape)
        if not connections:
            logging.info("{}No connections.".format(SPACE * 4))
            continue

        logging.info("{}connections:".format(SPACE * 4))
        for connection in connections:
            connectedObjectType = pm.objectType(connection)

            logging.info("{}- {} (type: {})".format(
                SPACE * 5, connection, connectedObjectType))

            if connectedObjectType == 'objectSet':
                logging.info(
                    "{}objectSet type detected! Listing sub_connections..."
                    .format(SPACE * 6))

                sub_connections = pm.listConnections(connection)
                if not sub_connections:
                    logging.info("{}No sub_connections.".format(SPACE * 7))
                    continue

                logging.info("{}sub_connections:".format(SPACE * 7))
                for sub_connection in sub_connections:
                    connectedSubObjectType = pm.objectType(
                        sub_connection)
                    logging.info("{}- {} (type: {})".format(
                        SPACE * 8, sub_connection, connectedSubObjectType))
                    if connectedSubObjectType == seeked_deformer_type:
                        logging.info(
                            "{}connectedSubObject of seeked_deformer_type ({})"
                            " detected!"
                            .format(SPACE * 8, seeked_deformer_type))
                        if sub_connection not in skinClusters:
                            logging.info(
                                "{}Adding '{}' to the skinClusters list..."
                                .format(SPACE * 9, sub_connection))
                            skinClusters.append(sub_connection)
                        else:
                            logging.info(
                                "{}connectedSubObjectType has already "
                                "been added to the skinClusters list."
                                .format(SPACE * 9, SPACE))
    return skinClusters


def create_skin_cluster(item, joints, name='', kwargs={}, indent=0):
    logging.debug("{}Creating skinCluster...".format(SPACE * (0 + indent)))
    logging.info('{}source_influences: {}'.format(
        SPACE * (1 + indent), joints))
    logging.info('{}destination_geo: {}'.format(SPACE * (1 + indent), item))

    if not name:
        name = '{}_skinCluster'.format(item.shortName())

    pm.select(clear=True)

    logging.info(
        "pm.skinCluster({}, '{}', tsb=True, name='{}', **{})".format(
            joints, item, name, kwargs))

    skin_cluster = pm.skinCluster(
        joints, item, tsb=True, name=name, **kwargs)
    return skin_cluster


def get_single_influenced_items(items):
    """
    :param items: List of maya items
    :return: items that have only one active influence Usefull to switch for a
    constraint to reduce evaluation time.
    :rtype: list
    """
    if not items:
        raise RuntimeError('No items given.')

    logging.debug('items:')
    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))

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
                logging.debug(
                    "{}item '{}' has only one influence".format(
                        SPACE * 2, item))
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    # Print result
    logging.info('Found {} items with single influence:'.format(
        len(single_influenced_items)))
    for item, influence in single_influenced_items:
        logging.info('{}- {}'.format(SPACE, item))

    if not_skinned_items:
        logging.info('Found {} items without any skinCluster:'.format(
            len(not_skinned_items)))
        for item in not_skinned_items:
            logging.info('{}- {}'.format(SPACE, item))

    return single_influenced_items


def get_skin_data(raw_item):
    """
    :param raw_item: maya item name (can be a long name)
    :return: Get Skin Data from a skinned object.
    :rtype: dict
    """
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
    skin_clusters = get_skin_cluster(item)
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
    """
    Apply Dict.
    :param
    """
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


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    mc.select(geo, replace=True)
    logging.info('current selection: {}'.format(mc.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


def normalize_weights(geo, skin_cluster):
    """
    Normalize skin weights on given geometry and skinCluster
    """
    current_selection = pm.ls(sl=True)
    pm.select(geo, replace=True)
    logging.info(
        'normalizing weights on geo: \'{}\' (skinCluster: \'{}\')'.format(
            geo, skin_cluster))
    result = pm.skinPercent(skin_cluster, normalize=True)
    pm.select(current_selection, r=True)
    return result
