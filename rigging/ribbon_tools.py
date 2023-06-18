from smks_core.logging import LOGGER, Indent
import maya.cmds as mc
import pymel.core as pm


def get_uv_coordinates(surf_shape, position):
    LOGGER.debug('surf_shape: {}'.format(surf_shape))
    LOGGER.debug('position: {}'.format(position))
    # surf_shapes = mc.listRelatives(surf, shapes=True, noIntermediate=True)
    # LOGGER.debug('surf_shapes: {}'.format(surf_shapes))
    # if not surf_shapes:
    #     raise RuntimeError('surface {} has no shape'.format(surf))
    # if len(surf_shapes) > 1:
    #     raise IndexError(
    #         'More than 1 shape found for surface item {}.'.format(surf))
    # surf_shape = surf_shapes[0]
    closest_point_on_surface = mc.createNode(
        'closestPointOnSurface',
        n='_'.join([surf_shape, 'closest', 'point', 'on', 'surface']))
    mc.connectAttr(
        '.'.join([surf_shape, 'worldSpace[0]']),
        '.'.join([closest_point_on_surface, 'inputSurface']), force=True)
    mc.setAttr(
        '.'.join([closest_point_on_surface, 'inPosition']), *position)
    uv_val = []
    for channel in 'UV':
        uv_val.append(mc.getAttr(
            '{}.parameter{}'.format(closest_point_on_surface, channel)))
    return uv_val


def attach_ribbon(radii, leader_anim_nulls, leader_anims):
    """
    Attach to ribbon to leader_anims
    :param radii:
    :type radii: list
    :param leader_anim_nulls:
    :type leader_anim_nulls:
    :param leader_anims:
    :type leader_anims:
    """
    for i, (jnt, anim_null) in enumerate(zip(radii, leader_anim_nulls)):
        if jnt:
            LOGGER.info(f'[{i}] Constraining jnt {jnt} > anim_null '
                        f'{anim_null}...')
            pm.parentConstraint(jnt, anim_null, mo=False)
        else:
            prev_leader_anim = leader_anims[i - 1]
            next_leader_anim = leader_anims[i + 1]
            pm.parentConstraint(prev_leader_anim, next_leader_anim,
                                anim_null, mo=False)
            LOGGER.info(f'[{i}] Constraining prev_leader_anim'
                        f'next_leader_anim '
                        f'{prev_leader_anim}, {next_leader_anim} > '
                        f'anim_null {anim_null}...')
