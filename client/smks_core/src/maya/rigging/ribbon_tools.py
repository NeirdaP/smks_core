from __future__ import annotations

from maya import cmds

import pymel.core as pm

from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.smks_utils.logging import LOGGER


def get_uv_coordinates(surf_shape, position):
    LOGGER.debug('surf_shape: {}'.format(surf_shape))
    LOGGER.debug('position: {}'.format(position))
    # surf_shapes = cmds.listRelatives(surf, shapes=True, noIntermediate=True)
    # LOGGER.debug('surf_shapes: {}'.format(surf_shapes))
    # if not surf_shapes:
    #     raise RuntimeError('surface {} has no shape'.format(surf))
    # if len(surf_shapes) > 1:
    #     raise IndexError(
    #         'More than 1 shape found for surface item {}.'.format(surf))
    # surf_shape = surf_shapes[0]
    closest_point_on_surface = cmds.createNode(
            MayaDgType.CLOSEST_POINT_ON_SURFACE.value,
            n=f"{surf_shape}_closest_point_on_surface")
    cmds.connectAttr(f"{surf_shape}.worldSpace[0]",
                   f"{closest_point_on_surface}.inputSurface",
                   force=True)
    cmds.setAttr(f"{closest_point_on_surface}.inPosition", *position)
    uv_val = []
    for channel in 'UV':
        uv_val.append(cmds.getAttr(
            '{}.parameter{}'.format(closest_point_on_surface, channel)))
    return uv_val


def attach_ribbon(radii: list | tuple, leader_anim_nulls: list | tuple):
    """
    Attach a ribbon to leader_anims
    Args:
        radii:
        leader_anim_nulls:
    """
    for i, (jnt, anim_null) in enumerate(zip(radii, leader_anim_nulls)):
        LOGGER.info(f'[{i}] Constraining jnt: {jnt} > anim_null: '
                    f'{anim_null}...')
        pm.parentConstraint(jnt, anim_null, mo=False)
