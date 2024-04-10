from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
import pymel.core as pm
from smks_core.maya import attributes, xforms, decorators, lib
from smks_core.maya.skinning.get import get_skin_cluster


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
    mc.progressWindow(edit=True, maxValue=len(vertices))
    for progress, vertex in enumerate(vertices):
        LOGGER.debug('{} {}'.format(SPACE, vertex))
        mc.progressWindow(
            edit=True,
            progress=progress,
            status='Getting infulence data from vertex {}/{}'.format(
                progress, len(vertices)))

        influences = pm.skinPercent(
            skin_cluster, vertex, transform=None, ignoreBelow=0.1, query=True)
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


@decorators.undoable
def create_puppet_from_skin(
        skinned_geo, suffix='msh', matrix_Constraint=False, create_set=True):
    if not skinned_geo:
        raise RuntimeError('Please provide a skinned_geo name')
    if not pm.objExists(skinned_geo):
        raise RuntimeError('Provided skinned_geo {} does not exist'.format(
            str(skinned_geo)))

    suffix = '_'.join(['puppet', suffix])

    # disable all deformations first

    LOGGER.info('Initializing progressBar...')
    progress = 0
    mc.progressWindow(
        title='Creating puppet from skin', progress=progress,
        isInterruptable=True, maxValue=100)

    influence_dict = get_influence_dict(skinned_geo)

    geo_short = skinned_geo.split('|')[-1].split(':')[-1]
    group = pm.createNode('transform', n='{}_puppet_grp'.format(geo_short))

    # LOGGER.info('faces:')
    # for face in faces:
    #     LOGGER.info('{}- {}'.format(SPACE, face))

    LOGGER.info('Initializing progressBar...')
    progress = 0
    LOGGER.info('influences:')
    mc.progressWindow(edit=True, maxValue=len(influence_dict))
    for influence, vertices in influence_dict.items():
        mc.progressWindow(
            edit=True,
            progress=progress,
            status='Creating element {}/{} from influence: {} '.format(
                progress, len(influence_dict), influence))
        influence_short = influence.split('|')[-1].split(':')[-1]
        dupli = pm.duplicate(
            skinned_geo, n='_'.join([influence_short, suffix]))[0]
        attributes.lock_attributes(
            ['{}.{}'.format(dupli, _) for _ in lib.XFORM_ATTRIBUTES],
            lock=False, keyable=True, channel_box=True)
        all_faces = pm.ls('{}.f[*]'.format(dupli), flatten=True)

        LOGGER.info('{}- {}'.format(SPACE, influence))
        LOGGER.debug('{}vertices:'.format(SPACE * 2))
        for vertex in vertices:
            LOGGER.debug('{}- {}'.format(SPACE * 3, vertex))
        faces = pm.polyListComponentConversion(vertices, toFace=True)
        faces = ['{}.{}'.format(dupli, _.split('.')[-1]) for _ in faces]
        LOGGER.info('{}faces:'.format(SPACE * 2))
        for face in faces:
            LOGGER.info('{}- {}'.format(SPACE * 3, face))
        pm.select(all_faces, r=True)
        pm.select(faces, d=True)
        pm.delete()

        pm.select(clear=True)
        LOGGER.info('{}Constraining {} by {}'.format(
            SPACE * 2, dupli, influence))
        if matrix_Constraint:
            xforms.matrix_constraint(influence, dupli)
        else:
            pm.parentConstraint(influence, dupli, mo=True)
            pm.scaleConstraint(influence, dupli, mo=True)

        if create_set:
            pm.sets(influence, dupli, n='{}_puppet_set'.format(
                dupli.split('|')[-1]))

        pm.parent(dupli, group, a=True)[0]
        progress += 1

    # re-enable deformations

    mc.progressWindow(endProgress=1)


@decorators.undoable
def create_puppets_from_skins(skinned_geometries, suffix='msh'):
    for skinned_geo in skinned_geometries:
        create_puppet_from_skin(skinned_geo, suffix=suffix)
