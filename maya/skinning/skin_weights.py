import pymel.core as pm
from maya import cmds, mel
import time
from smks_core.maya.decorators import undoable
from smks_core.logging import LOGGER, SPACE
from .get import get_skin_weights_from_skin_dict
from .get import get_skin_influences_from_skin_dict
from .get import get_max_influences_weights_from_skin_dict


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    cmds.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(cmds.ls(sl=True)))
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
    try:
        pm.skinPercent(skin_cluster, normalize=True)
    except RuntimeError as e:
        LOGGER.warning(str(e))
    finally:
        pm.select(current_selection, r=True)


@undoable
def set_skin_data_from_dict(item, skin_dict, ignore_missing=True):
    """
    Apply Dict.
    :param
    """
    if not cmds.objExists(item):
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
            if cmds.objExists(inf):
                existing_influences.append(inf)
        if not existing_influences:
            raise RuntimeError(
                'All {} influences from skin data seem to be missing'.format(
                    len(influences)))
    else:
        existing_influences = list(influences)

    # create skinCluster
    LOGGER.debug('{}Setting newSkinCluster node...'.format(SPACE))
    skin_cluster = cmds.skinCluster(
        item, existing_influences,
        tsb=True, maximumInfluences=max_influences, obeyMaxInfluences=omi)[0]
    LOGGER.debug('{}skin_cluster: {}'.format(SPACE * 2, skin_cluster))

    LOGGER.debug('{}Setting vertices weights...'.format(SPACE))
    maximum = len(weights)

    progress = 0
    cmds.progressWindow(
        title='Setting Skin...',
        progress=progress,
        status='Vertex {}/{}'.format(0, maximum),
        isInterruptable=True,
        maxValue=maximum)

    for i, vertex_weights in enumerate(weights):
        # Check if the dialog has been cancelled
        if cmds.progressWindow(query=True, isCancelled=True):
            raise RuntimeError('Cancelled')

        cmds.progressWindow(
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
        cmds.skinPercent(
            skin_cluster, vertex, transformValue=weights_list,
            zeroRemainingInfluences=True, normalize=True)

    end = time.time()
    LOGGER.info('end: {}'.format(end))
    delta = end - start
    LOGGER.info(
        "Executed function 'set_skin_data' in {} second{}.".format(
            delta, 's' * (delta >= 2)))

    cmds.progressWindow(endProgress=1)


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
