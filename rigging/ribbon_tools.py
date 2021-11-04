from smks_core.utils.python import logging_tools
import maya.cmds as mc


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
