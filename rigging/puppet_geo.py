import logging
import pprint
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators, lib, skin, xforms


SPACE = ' ' * 4


def get_influence_dict(skinned_geo):
    skin_clusters = skin.get_skin_cluster(skinned_geo)
    if not skin_clusters:
        raise RuntimeError(
            'Given geometry {} has nos skinCluster attached.'.format(
                skinned_geo))
    skin_cluster = skin_clusters[0]
    logging.debug('skin_cluster: {}'.format(skin_cluster))

    vertices = mc.ls('{}.vtx[*]'.format(skinned_geo), flatten=True)
    influence_dict = {}
    mc.progressWindow(edit=True, maxValue=len(vertices))
    for progress, vertex in enumerate(vertices):
        logging.debug('{} {}'.format(SPACE, vertex))
        mc.progressWindow(
            edit=True,
            progress=progress,
            status='Getting infulence data from vertex {}/{}'.format(
                progress, len(vertices)))

        influences = mc.skinPercent(
            skin_cluster, vertex, transform=None, ignoreBelow=0.1, query=True)
        logging.debug('{}influences:'.format(SPACE * 2))
        higher_value = 0
        stronger_influence = None
        for influence in influences:
            logging.debug('{} {}'.format(SPACE * 3, influence))
            weight = mc.skinPercent(
                skin_cluster, vertex, transform=influence, query=True)
            logging.debug('{} {}'.format(SPACE * 4, weight))
            if weight > higher_value:
                logging.debug('{}Updating higher_value'.format(SPACE * 5))
                higher_value = weight
                logging.debug('{}higher_value: {}'.format(
                    SPACE * 6, higher_value))

                logging.debug(
                    '{}Updating stronger_influence'.format(SPACE * 5))
                stronger_influence = influence
                logging.debug('{}stronger_influence: {}'.format(
                    SPACE * 6, stronger_influence))
        if stronger_influence not in influence_dict.keys():
            influence_dict[stronger_influence] = []
        influence_dict[stronger_influence].append(vertex)

    # pprint.pprint(influence_dict)

    return influence_dict


@decorators.undoable
def create_puppet_from_skin(
        skinned_geo, suffix='msh', matrix_Constraint=False, create_set=True):
    if not skinned_geo:
        raise RuntimeError('Please provide a skinned_geo name')
    if not mc.objExists(skinned_geo):
        raise RuntimeError('Provided skinned_geo {} does not exist'.format(
            skinned_geo))

    suffix = '_'.join(['puppet', suffix])

    # disable all deformations first

    logging.info('Initializing progressBar...')
    progress = 0
    mc.progressWindow(
        title='Creating puppet from skin', progress=progress,
        isInterruptable=True, maxValue=100)

    influence_dict = get_influence_dict(skinned_geo)

    geo_short = skinned_geo.split('|')[-1].split(':')[-1]
    group = mc.createNode('transform', n='{}_puppet_grp'.format(geo_short))

    # logging.info('faces:')
    # for face in faces:
    #     logging.info('{}- {}'.format(SPACE, face))

    logging.info('Initializing progressBar...')
    progress = 0
    logging.info('influences:')
    mc.progressWindow(edit=True, maxValue=len(influence_dict))
    for influence, vertices in influence_dict.iteritems():
        mc.progressWindow(
            edit=True,
            progress=progress,
            status='Creating element {}/{} from influence: {} '.format(
                progress, len(influence_dict), influence))
        influence_short = influence.split('|')[-1].split(':')[-1]
        dupli = mc.duplicate(
            skinned_geo, n='_'.join([influence_short, suffix]))[0]
        attributes.lock_attributes(
            ['{}.{}'.format(dupli, _) for _ in lib.XFORM_ATTRIBUTES],
            lock=False, keyable=True, channelBox=True)
        all_faces = mc.ls('{}.f[*]'.format(dupli), flatten=True)

        logging.info('{}- {}'.format(SPACE, influence))
        logging.debug('{}vertices:'.format(SPACE * 2))
        for vertex in vertices:
            logging.debug('{}- {}'.format(SPACE * 3, vertex))
        faces = mc.polyListComponentConversion(vertices, toFace=True)
        faces = ['{}.{}'.format(dupli, _.split('.')[-1]) for _ in faces]
        logging.info('{}faces:'.format(SPACE * 2))
        for face in faces:
            logging.info('{}- {}'.format(SPACE * 3, face))
        mc.select(all_faces, r=True)
        mc.select(faces, d=True)
        mc.delete()

        mc.select(clear=True)
        logging.info('{}Constraining {} by {}'.format(
            SPACE * 2, dupli, influence))
        if matrix_Constraint:
            xforms.matrix_constraint(influence, dupli)
        else:
            mc.parentConstraint(influence, dupli, mo=True)
            mc.scaleConstraint(influence, dupli, mo=True)

        if create_set:
            mc.sets(influence, dupli, n='{}_puppet_set'.format(
                dupli.split('|')[-1]))

        dupli = mc.parent(dupli, group, a=True)[0]
        progress += 1

    # re-enable deformations

    mc.progressWindow(endProgress=1)


@decorators.undoable
def create_puppets_from_skins(skinned_geometries, suffix='msh'):
    for skinned_geo in skinned_geometries:
        create_puppet_from_skin(skinned_geo, suffix=suffix)
