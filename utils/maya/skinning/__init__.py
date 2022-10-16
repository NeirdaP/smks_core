"""Skin Module."""
from smks_core.logging import LOGGER, SPACE
import time
from maya import cmds as mc
from maya import mel
import pymel.core as pm
from smks_core.utils.maya import decorators, lib
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya.xforms import TRANSFORM_TYPES, PM_TRANSFORM_TYPES
from smks_core.utils.maya.shapes import DEFORMABLE_TYPES
from smks_core.utils.maya.pymel_tools import

SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')
PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)

TRANSFORM_TYPES = list(TRANSFORM_TYPES) + list(PM_TRANSFORM_TYPES)
SKIN_SOURCE_TYPES = list(SKIN_SOURCE_TYPES) + \
    list(PM_SKIN_SOURCE_TYPES)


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
    LOGGER.info("{}Identifying shapes from item...".format(
        SPACE))
    shapes = []
    if type(item) in TRANSFORM_TYPES:
        shapes = item.getShapes()
    elif type(item) in SKIN_SOURCE_TYPES:
        shapes.append(item)

    LOGGER.info("{}shapes:".format(SPACE))
    for shape in shapes:
        LOGGER.info("{}- {} ({})".format(SPACE * 2, shape, type(shape)))

    return shapes


def get_skin_cluster(item, sought_deformer_type=pm.nodetypes.SkinCluster):
    """
    :param item: skinned geometry
    :param sought_deformer_type: string of deformer type (Optional)
    :return: skinCluster node that deforms given item.
    """
    LOGGER.info('item: {}'.format(item))
    if not pm.objExists(item):
        raise RuntimeError("{}item '{}' doesn't exist".format(SPACE, item))

    item = pymel_tools.get_pymel_item(item)

    valid = TRANSFORM_TYPES + SKIN_SOURCE_TYPES
    LOGGER.info('valid: {}'.format(valid))
    if type(item) not in valid:
        LOGGER.info('Valid types are: {}'.format(valid))
        raise TypeError(
            'Expected a single type item, got type: {} (see script editor for '
            'more information about valid types)'.format(type(item)))

    LOGGER.info('item: {} (type: {})'.format(item, type(item)))

    # Get Shapes --------------------------------------------------------------
    shapes = get_shapes(item)

    # -------------------------------------------------------------------------

    # Searching for related skin Cluster --------------------------------------
    LOGGER.info(
        "{}Getting related skinCluster from each shape...".format(SPACE))

    skin_clusters = []
    for shape in shapes:
        LOGGER.info("{}- shape: {}".format(SPACE * 2, shape))

        LOGGER.info("{}listing shape's connections...".format(SPACE * 3))

        connections = pm.listConnections(shape)
        if not connections:
            LOGGER.info("{}No connections.".format(SPACE * 4))
            continue

        LOGGER.info("{}connections:".format(SPACE * 4))
        for connection in connections:
            connected_object_type = pm.objectType(connection)

            LOGGER.info("{}- {} (type: {})".format(
                SPACE * 5, connection, connected_object_type))

            if isinstance(connection, sought_deformer_type):
                LOGGER.info(
                    "{}connection of sought_deformer_type ({}) detected!"
                    .format(SPACE * 6, sought_deformer_type))
                if connection not in skin_clusters:
                    LOGGER.info(
                        "{}Adding '{}' to the skin_clusters list..."
                        .format(SPACE * 7, connection))
                    skin_clusters.append(connection)

            if isinstance(connection, pm.nodetypes.ObjectSet):
                LOGGER.info(
                    "{}objectSet type detected! Listing sub_connections..."
                    .format(SPACE * 6))

                sub_connections = pm.listConnections(connection)
                if not sub_connections:
                    LOGGER.info("{}No sub_connections.".format(SPACE * 7))
                    continue

                if isinstance(connection, pm.nodetypes.ShadingEngine):
                    LOGGER.info("{}connection is a ShadingEngine.".format(
                        SPACE * 7))
                    continue
                LOGGER.info("{}sub_connections:".format(SPACE * 7))
                for sub_connection in sub_connections:
                    # connected_sub_object_type = pm.objectType(
                    #     sub_connection)
                    # connected_sub_object_type = sub_connection.type()
                    # LOGGER.info("{}- {} (type: {})".format(
                    #     SPACE * 8, sub_connection, connected_sub_object_type))
                    LOGGER.info('sub_connection: {}'.format(sub_connection))
                    LOGGER.info('type(sub_connection): {}'.format(
                        type(sub_connection)))
                    LOGGER.info('sought_deformer_type: {}'.format(
                        sought_deformer_type))
                    if isinstance(sub_connection, sought_deformer_type):
                        LOGGER.info(
                            "{}sub_connection of sought_deformer_type ({})"
                            " detected!"
                            .format(SPACE * 8, sought_deformer_type))
                        if sub_connection not in skin_clusters:
                            LOGGER.info(
                                "{}Adding '{}' to the skin_clusters list..."
                                .format(SPACE * 9, sub_connection))
                            skin_clusters.append(sub_connection)
                        else:
                            LOGGER.info(
                                "{}connectedSubObjectType has already "
                                "been added to the skin_clusters list."
                                .format(SPACE * 9, SPACE))
                    else:
                        LOGGER.info(
                            "{}connected_sub_object_type is not an instance "
                            "of sought_deformer_type ({})"
                            " detected!"
                            .format(SPACE * 8, sought_deformer_type))
    if not skin_clusters:
        LOGGER.warning(
            'No skin cluster could be found from given item \'{}\''.format(
                item))
        return None
    if len(skin_clusters) > 1:
        raise IndexError(
            'More than one skinCluster has been found on item \'{}\''.format(
                item))
    return skin_clusters[0]


def create_skin_cluster(item, joints, name='', kwargs={}, indent=0):
    item = pymel_tools.get_pymel_item(item)
    LOGGER.info("{}Creating skinCluster...".format(SPACE * (0 + indent)))
    LOGGER.info('{}source_influences: {}'.format(
        SPACE * (1 + indent), joints))
    LOGGER.info('{}destination_geo: {}'.format(SPACE * (1 + indent), item))

    joints = [pymel_tools.get_pymel_item(jnt) for jnt in joints]

    if not name:
        name = '{}_skinCluster'.format(item.nodeName())

    pm.select(clear=True)

    LOGGER.info(
        "pm.skinCluster({}, '{}', tsb=True, name='{}', **{})".format(
            [j.name() for j in joints], item, name, kwargs))

    skin_cluster = pm.skinCluster(
        joints, item, tsb=True, name=name, **kwargs)

    LOGGER.info('Created sinCluster node: {}'.format(skin_cluster))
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

    LOGGER.debug('items:')
    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))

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
                LOGGER.debug(
                    "{}item '{}' has only one influence".format(
                        SPACE * 2, item))
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    # Print result
    LOGGER.info('Found {} items with single influence:'.format(
        len(single_influenced_items)))
    for item, influence in single_influenced_items:
        LOGGER.info('{}- {}'.format(SPACE, item))

    if not_skinned_items:
        LOGGER.info('Found {} items without any skinCluster:'.format(
            len(not_skinned_items)))
        for item in not_skinned_items:
            LOGGER.info('{}- {}'.format(SPACE, item))

    return single_influenced_items


def get_skin_data(raw_item):
    """
    :param raw_item: maya item name (can be a long name)
    :return: Get Skin Data from a skinned object.
    :rtype: dict
    """
    start = time.time()
    LOGGER.info('start: {}'.format(start))

    # ProgressWindow
    mc.progressWindow(
        title='Getting Skin Data...', progress=0,
        status='Gathering informations from item...', maxValue=100,
        isInterruptable=True)

    LOGGER.debug('raw_item: {}'.format(raw_item))
    item = raw_item.split('|')[-1]
    # item = raw_item.split(':')[-1]

    LOGGER.debug('item: {}'.format(item))

    # get vertices
    LOGGER.debug('Listing flatten vertices...')
    print(type(False))
    vertices = mc.ls('{}.vtx[*]'.format(item), flatten=1)
    LOGGER.debug('vertices: {}'.format(vertices))

    # ProgressWindow
    maximum = len(vertices)
    mc.progressWindow(edit=True, maxValue=maximum)

    # get skinCluster
    skin_clusters = get_skin_cluster(item)
    if len(skin_clusters) > 1:
        raise RuntimeError('More than one skinCluster found.')
    skin_cluster = skin_clusters[0]
    LOGGER.debug('skin_cluster: {}'.format(skin_cluster))

    # get_influences
    influences = mc.skinCluster(skin_cluster, query=True, inf=True)
    LOGGER.debug('influences: {}'.format(influences))

    max_influences = mc.skinCluster(skin_cluster, query=True, mi=True)
    LOGGER.debug('max_influences: {}'.format(max_influences))

    skin_dict = {}
    weights = []

    for v_index, vertex in enumerate(vertices):
        if mc.progressWindow(query=True, isCancelled=True):
            raise RuntimeError('Cancelled')
        LOGGER.debug('{}vertex [{}]: {}'.format(SPACE, vertex, v_index))

        predicted_vertex = '{}.vtx[{}]'.format(item, v_index)
        LOGGER.debug('{}predicted_vertex: {}'.format(SPACE, predicted_vertex))
        if vertex != predicted_vertex:
            raise RuntimeError('Unable to predict vertex name')

        vertex_dict = {}
        # query influences
        for i, influence in enumerate(influences):
            weight = mc.skinPercent(
                skin_cluster, vertex, transform=influence, query=True)
            if weight:
                LOGGER.debug('{}influence: {}'.format(SPACE * 2, influence))
                LOGGER.debug('{}weight: {}'.format(SPACE * 3, weight))
                vertex_dict[i] = weight
        weights.append(vertex_dict)
        LOGGER.debug('setting vertex {}'.format(i))
        mc.progressWindow(
            edit=True, progress=v_index, status='Vertex {}/{}'
            .format(v_index, maximum))

    skin_dict['weights'] = weights
    skin_dict['influences'] = influences
    skin_dict['max_influences'] = max_influences

    end = time.time()
    LOGGER.info('end: {}'.format(end))
    delta = end - start
    LOGGER.info(
        "Executed function 'set_skin_data' in {} second{}.".format(
            delta, 's' * (delta >= 2)))
    mc.progressWindow(endProgress=1)

    return skin_dict


def get_skin_influences_from_skin_dict(skin_dict):
    return skin_dict.get('influences')


def get_skin_weights_from_skin_dict(skin_dict):
    return skin_dict.get('weights')


def get_max_influences_weights_from_skin_dict(skin_dict):
    return skin_dict.get('max_influences', 5)


@decorators.undoable
def set_skin_data_from_dict(item, skin_dict, ignore_missing=True):
    """
    Apply Dict.
    :param
    """
    if not mc.objExists(item):
        raise NameError('item {} does not exist'.format(item))

    start = time.time()
    LOGGER.info('start: {}'.format(start))

    LOGGER.debug('item: {}'.format(item))

    # LOGGER.debug('{0}skin_dict{0}'.format(' ' * 80))
    # pprint.pprint(skin_dict)

    influences = get_skin_influences_from_skin_dict(skin_dict)
    weights = get_skin_weights_from_skin_dict(skin_dict)
    max_influences = get_max_influences_weights_from_skin_dict(skin_dict)
    omi = True if max_influences else False

    LOGGER.debug('influences: {}'.format(influences))
    LOGGER.debug('weights: {}'.format(weights))
    LOGGER.debug('max_influences: {}'.format(max_influences))
    LOGGER.debug('omi: {}'.format(omi))

    if ignore_missing:
        existing_influences = []
        LOGGER.debug('{}Looking for missing influences...'.format(SPACE))
        for inf in influences:
            if mc.objExists(inf):
                existing_influences.append(inf)
        if not existing_influences:
            raise RuntimeError(
                'All {} influences from skin data seem to be missing'.format(
                    len(influences)))
    else:
        existing_influences = list(influences)

    # create skinCluster
    LOGGER.debug('{}Setting newSkinCluster node...'.format(SPACE))
    skin_cluster = mc.skinCluster(
        item, existing_influences,
        tsb=True, maximumInfluences=max_influences, obeyMaxInfluences=omi)[0]
    LOGGER.debug('{}skin_cluster: {}'.format(SPACE * 2, skin_cluster))

    LOGGER.debug('{}Setting vertices weights...'.format(SPACE))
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
        LOGGER.debug('{}- vertex: {}'.format(SPACE * 2, vertex))
        weights_list = []
        LOGGER.debug('{}Getting vertex weights_list...'.format(SPACE * 3))
        for inf_index, weight_value in vertex_weights.items():
            influence = influences[inf_index]
            if influence in existing_influences:
                weights_list.append((influence, weight_value))
        LOGGER.debug('{}weights_list: {}'.format(SPACE * 4, weights_list))

        LOGGER.debug('{}Setting skinPercent...'.format(SPACE * 3))
        mc.skinPercent(
            skin_cluster, vertex, transformValue=weights_list,
            zeroRemainingInfluences=True, normalize=True)

    end = time.time()
    LOGGER.info('end: {}'.format(end))
    delta = end - start
    LOGGER.info(
        "Executed function 'set_skin_data' in {} second{}.".format(
            delta, 's' * (delta >= 2)))

    mc.progressWindow(endProgress=1)


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    mc.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(mc.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


def normalize_weights(geo, skin_cluster):
    """
    Normalize skin weights on given geometry and skinCluster
    """
    current_selection = pm.ls(sl=True)
    pm.select(geo, replace=True)
    LOGGER.info(
        'normalizing weights on geo: \'{}\' (skinCluster: \'{}\')'.format(
            geo, skin_cluster))
    result = pm.skinPercent(skin_cluster, normalize=True)
    pm.select(current_selection, r=True)
    return result


def remove_unused_influences(item, target_influences=[]):
    """
    removeUnusedInfluences from given skin_cluster.
    The MEL version runs slowly, over every influence one at a time.

    :param skin_cluster: maya skinCluster node name (str, pm.nt.SkinCluster)
    :param: target_influences (optionnal) allows to look for unused influences
     only in this list instead of all the skin cluster's influences
    :return: list of removed influences
    :rtype: list
    """
    skin_cluster = get_skin_cluster(item)
    all_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    weighted_influences = pm.skinCluster(skin_cluster, q=True, wi=True)
    unused_influences = [
        inf for inf in all_influences if inf not in weighted_influences]
    if target_influences:
        unused_influences = [
            inf for inf in all_influences
            if inf in target_influences
            if inf not in weighted_influences
        ]
    LOGGER.info('{}/{} influences appear to be unused.'.format(
        len(unused_influences), len(all_influences)))
    LOGGER.info('unused_influences')
    for influence in unused_influences:
        LOGGER.info('{}- {}'.format(SPACE, influence))
    pm.skinCluster(skin_cluster, e=True, removeInfluence=unused_influences)
    LOGGER.info('Removed {} unused influences.'.format(
        len(unused_influences)))
    return unused_influences


def reset_skin(deform=None, color_mode='seq_idx', fromsel=True):
    """
    Refresh bind pre-matrices of given skinClusters.
    :param str or None color_mode:
    :param list deform: List of skinClusters
    :param bool fromsel: Get skinClusters to process from current selection
    :return:
    """
    sel = mc.ls(sl=1)
    mayaversion = mc.about(v=1)
    allinfs = []

    if fromsel:
        cplist = mc.polyListComponentConversion(sel, tv=1)
        obj = list(set([a.split('.')[0] for a in cplist]))
        deform = [
            i for j in
            tuple(mc.ls(mc.listHistory(a), typ='skinCluster') for a in obj)
            for i in j]

    for item in deform:
        infs = mc.skinCluster(item, q=1, inf=1)
        allinfs += infs

        dagpose = mc.listConnections(infs, t='dagPose')
        if dagpose:
            mc.delete(dagpose)

        # Get number of used influence from last matrix attribute index
        macount = int(
            mc.listAttr(item + '.ma', m=1)[-1].split('[')[1][:-1]) + 1

        # Get ordered list of influences including disconnected matrix input
        ma = [a[0] for a in (
            mc.listConnections(item + '.ma[{0}]'.format(i), s=1, d=0) or ['']
            for i in range(macount))]
        infidx = [ma.index(i) for i in infs]

        for i, inf in enumerate(infs):
            wim = mc.getAttr(inf + '.wim')
            if mc.getAttr('{}.pm[{}]'.format(item, infidx[i]), se=1):
                mc.setAttr(
                    '{}.pm[{}]'.format(item, infidx[i]), typ='matrix', *wim)
            if not mc.objExists(inf + '.liw'):
                mc.addAttr(
                    inf, ln='lockInfluenceWeights', sn='liw', at='bool',
                    ci=True, min=0, max=1)
            try:
                mc.connectAttr(inf + '.liw', '{}.lw[{}]'.format(
                    item, infidx[i]), f=True)
                mc.connectAttr(inf + '.obcc', '{}.ifcl[{}]'.format(
                    item, infidx[i]), f=True)
            except Exception:
                pass

        # New oddity in Maya 2016 ...
        if mayaversion >= 2016:
            mc.skinCluster(item, e=1, rbm=True)

        # Refresh geometry matrix
        geo = mc.skinCluster(item, q=1, g=1)
        if geo:
            gm = mc.getAttr(geo[0] + '.wm')
            if mc.getAttr('{}.gm'.format(item), se=1):
                mc.setAttr(item + '.gm', *gm, type='matrix')

        print((item + ' reset done.'))

    mc.select(allinfs, r=1)
    mc.dagPose(sl=True, s=1, bp=True, n='bindPose1')

    mc.select(sel, r=1)