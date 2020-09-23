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
    for vertex in vertices:
        logging.debug('{} {}'.format(SPACE, vertex))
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

    pprint.pprint(influence_dict)

    return influence_dict


@decorators.undoable
def create_puppet_from_skin(skinned_geo, suffix='msh'):
    if not skinned_geo:
        raise RuntimeError('Please provide a skinned_geo name')
    if not mc.objExists(skinned_geo):
        raise RuntimeError('Provided skinned_geo {} does not exist'.format(
            skinned_geo))

    suffix = '_'.join(['puppet', suffix])

    # disable all deformations first

    influence_dict = get_influence_dict(skinned_geo)

    group = mc.createNode('transform', n='{}_puppet_grp'.format(skinned_geo))

    # logging.info('faces:')
    # for face in faces:
    #     logging.info('{}- {}'.format(SPACE, face))

    logging.info('influences:')
    for influence, vertices in influence_dict.iteritems():
        dupli = mc.duplicate(
            skinned_geo, n='_'.join([influence, suffix]))[0]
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
        xforms.matrix_constraint(influence, dupli)

        dupli = mc.parent(dupli, group, a=True)[0]

    # re-enable deformations
