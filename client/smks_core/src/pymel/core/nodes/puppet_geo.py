# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.core.nodes.attributes.lock_utils import lock_attributes

# Local Relative Imports
from .skin_cluster_utils import get_influence_dict


@undoable
def create_puppet_from_skin(skinned_geo, suffix='msh', matrix_constraint=False,
                            create_set=True):
    if not skinned_geo:
        raise RuntimeError('Please provide a skinned_geo name')
    if not pm.objExists(skinned_geo):
        raise RuntimeError(f'Provided skinned_geo {str(skinned_geo)} does not '
                           f'exist')

    suffix = '_'.join(['puppet', suffix])

    # disable all deformations first

    LOGGER.info('Initializing progressBar...')
    progress = 0
    cmds.progressWindow(title='Creating puppet from skin', progress=progress,
                      isInterruptable=True, maxValue=100)

    influence_dict = get_influence_dict(skinned_geo)

    geo_short = skinned_geo.split('|')[-1].split(':')[-1]
    group = pm.createNode('transform', n=f'{geo_short}_puppet_grp')

    # LOGGER.info('faces:')
    # for face in faces:
    #     LOGGER.info('{}- {}'.format(SPACE, face))

    LOGGER.info('Initializing progressBar...')
    progress = 0
    LOGGER.info('influences:')
    cmds.progressWindow(edit=True, maxValue=len(influence_dict))
    for influence, vertices in influence_dict.items():
        cmds.progressWindow(edit=True, progress=progress,
                          status=f'Creating element '
                                 f'{progress}/{len(influence_dict)} from '
                                 f'influence: {influence}.')
        influence_short = influence.split('|')[-1].split(':')[-1]
        dupli = pm.duplicate(skinned_geo,
                             n=f'{influence_short}_{suffix}')[0]
        lock_attributes([f'{dupli}.{_}' for _ in XFORM_ATTRIBUTES],
                        lock=False, keyable=True, channel_box=True)
        all_faces = pm.ls(f'{dupli}.f[*]', flatten=True)

        LOGGER.info(f'{SPACE}- {influence}')
        LOGGER.debug(f'{SPACE * 2}vertices:')
        for vertex in vertices:
            LOGGER.debug(f'{SPACE * 3}- {vertex}')
        faces = pm.polyListComponentConversion(vertices, toFace=True)
        faces = ['{}.{}'.format(dupli, _.split('.')[-1]) for _ in faces]
        LOGGER.info(f'{SPACE * 2}faces:')
        for face in faces:
            LOGGER.info(f'{SPACE * 3}- {face}')
        pm.select(all_faces, r=True)
        pm.select(faces, d=True)
        pm.delete()

        pm.select(clear=True)
        LOGGER.info(f'{SPACE * 2}Constraining {dupli} by {influence}')
        if matrix_constraint:
            matrix_constraint(influence, dupli)
        else:
            pm.parentConstraint(influence, dupli, mo=True)
            pm.scaleConstraint(influence, dupli, mo=True)

        if create_set:
            pm.sets(influence, dupli, n='{}_puppet_set'.format(
                dupli.split('|')[-1]))

        pm.parent(dupli, group, a=True)
        progress += 1

    # re-enable deformations

    cmds.progressWindow(endProgress=1)


@undoable
def create_puppets_from_skins(skinned_geometries, suffix='msh'):
    for skinned_geo in skinned_geometries:
        create_puppet_from_skin(skinned_geo, suffix=suffix)
