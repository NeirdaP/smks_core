from smks_core.src.smks_utils.logging import LOGGER
import maya.cmds as mc
import pymel.core as pm
from .constants import DEFAULT_AIM_AXIS, DEFAULT_UP_AXIS
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from ...pymel.core.utils import create_locator
from ..decorators import undoable


def create_auto_up(item, auto_up_axis=(0, 1, 0),
                   naming_convention=DEFAULT_NAMING_CONVENTION):
    # up_item = pm.createNode('locator', n='tmp_auto_up_loc')
    matrix = pm.xform(item, q=True, ws=True, matrix=True)
    up_item = create_locator(core_name='auto_up',
                             matrix=matrix,
                             naming_convention=naming_convention, parent=item,
                             extra_part='tmp', side=None)
    up_item.translate.set([_ * 10 for _ in auto_up_axis])
    pm.parent(up_item, world=True)
    return up_item


@undoable
def reorient_items(items,
                   aim_axis=DEFAULT_AIM_AXIS,
                   up_axis=DEFAULT_UP_AXIS,
                   auto_up_axis=DEFAULT_UP_AXIS):
    """item, target, up_item"""
    item = None
    target = None
    up_item = None
    auto_up_item = None
    if not items:
        raise RuntimeError('Expected at least one item got {}.'.format(items))
    if len(items) == 1:
        item = items[0]
    elif len(items) == 2:
        item, target = items
        if auto_up_axis:
            auto_up_item = create_auto_up(item, auto_up_axis)
    elif len(items) == 3:
        item, target, up_item = items
    else:
        raise RuntimeError('Expected at most 3 items, got {}'.format(
            len(items)))

    if not item:
        raise RuntimeError('Expected an item, got: {}.'.format(item))

    item_is_joint = pm.objectType(item) == 'joint'
    if not target:
        LOGGER.info(
            'Since no target has been provided, item will be self oriented.')
        item.rotate.set([0, 0, 0])
        if item_is_joint:
            item.jo.set([0, 0, 0])
        return item

    item_children = pm.listRelatives(item, c=True)
    if item_children:
        item_children = pm.parent(item_children, w=True)

    target_parent = target.getParent()
    # target_parents = pm.listRelatives(target, p=True)
    if target_parent:
        # target_parent = target_parents[0]
        pm.parent(target, w=True)

    LOGGER.info('item: {}'.format(item))
    LOGGER.info('target: {}'.format(target))
    LOGGER.info('target_parent: {}'.format(target_parent))

    # Set default aim and up settings
    settings = {'aimVector': aim_axis, 'upVector': up_axis}

    # If 3 items were provided for the reorient, the third item is considered
    # as an up object and settings dict is updated accordingly
    if up_item and auto_up_item:
        raise RuntimeError('Expected either an up_item or an auto_up_item, '
                           'got both: {}'.format([up_item, auto_up_item]))

    if up_item:
        LOGGER.info('up_item: {}'.format(up_item))
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = up_item
    elif auto_up_item:
        LOGGER.info('auto_up_item: {}'.format(auto_up_item))
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = auto_up_item

    # Create constraint
    LOGGER.info("pm.aimConstraint('{}', '{}', **{})".format(
        target, item, str(settings)))

    aim_constraint = pm.aimConstraint(
        target, item, **settings)
    LOGGER.info('aim_constraint: {}'.format(aim_constraint))
    # raise RuntimeError('TMP')
    pm.delete(aim_constraint)
    if auto_up_item:
        pm.delete(auto_up_item)

    if item_is_joint:
        LOGGER.info("Freezing joint ({})'s rotates...".format(item))
        pm.makeIdentity(item, apply=True, t=False, r=True, s=False)

    if item_children:
        pm.parent(item_children, item)

    if target_parent:
        pm.parent(target, target_parent)

    LOGGER.info(
        f"Successfully re-oriented '{item}' toward '{item}' on {aim_axis} aim "
        f"axis")
    return item


# @decorators.undoable
# def orient_joint(
#         args, maintainOffset=False,
#         aimVector=(1, 0, 0),
#         upVector=(0, 1, 0),
#         worldUpVector=(0, 1, 0)):
#     """
#     orient_joint.

#     aimConstraint(
#         [target...] object ,
#         [aimVector=[float, float, float]],
#         [layer=string],
#         [maintainOffset=boolean],
#         [name=string],
#         [offset=[float, float, float]],
#         [remove=boolean],
#         [skip=string],
#         [targetList=boolean],
#         [upVector=[float, float, float]],
#         [weight=float],
#         [weightAliasList=boolean],
#         [worldUpObject=name],
#         [worldUpType=string],
#         [worldUpVector=[float, float, float]])
#     """
#     stored_selection = pm.ls(sl=True)
#     pm.select(clear=True)
#     item = None
#     aim = None
#     up = None
#     if args:
#         args_amount = len(args)
#         item = args[0]
#         if args_amount > 1:
#             aim = args[1]
#             if args_amount > 2:
#                 up = args[2]
#     else:
#         LOGGER.error('args: {}'.format(args))
#         raise RuntimeError('Wrong args were passed.')
#     LOGGER.debug('item: {}'.format(item))
#     LOGGER.debug('aim: {}'.format(aim))
#     LOGGER.debug('up: {}'.format(up))

#     if not pm.objExists(item):
#         raise RuntimeError('Please provide at least one joint to orient')

#     is_joint = pm.objectType(item) == 'joint'

#     if args_amount == 1 and is_joint:
#         LOGGER.debug('Reorienting single joint...')
#         for attr in ('r', 'jo'):
#             full_attr = pm.Attribute(str(item) + '.' + str(attr))
#             LOGGER.debug('setting full_attr {} value to (0, 0, 0) ...'.format(
#                 full_attr))
#             # pm.setAttr(full_attr, 0, 0, 0)
#             full_attr.set(0, 0, 0)
#         return True

#     if not pm.objExists(aim):
#         raise RuntimeError(
#             'Please provide at least two items to aim at each other')

#     params_dict = {
#         'maintainOffset': maintainOffset,
#         'aimVector': aimVector,
#         'upVector': upVector,
#         'worldUpVector': worldUpVector,
#     }
#     if up:
#         if pm.objExists(up):
#             params_dict['worldUpType'] = 'object'
#             params_dict['worldUpObject'] = up

#     relatives_dict = {}
#     for maya_obj in (item, aim, up):
#         relatives_dict[maya_obj] = pm.listRelatives(maya_obj, ad=True)

#     sequences = ((item, aim), (item, up), (aim, item), (up, item))
#     parents_dict = {}
#     for a, b in sequences:
#         if a and relatives_dict[b]:
#             if a in relatives_dict[b]:
#                 parents_dict[a] = hierarchy.unparent(a)

#     for child, parent in parents_dict.iteritems():
#         LOGGER.debug(
#             'child {} is now unparented and his parent {} has been stored'
#             .format(child, parent))

#     LOGGER.debug('Creating aimConstraint...')
#     LOGGER.debug('params_dict:')
#     for key, value in params_dict.iteritems():
#         LOGGER.debug('{}- {}: {}'.format(SPACE, key, value))

#     LOGGER.debug(
#         'pm.aimConstraint({}, {}, **{}'.format(
#             aim, item, params_dict))
#     # return False
#     aim_constraint = pm.aimConstraint(aim, item, **params_dict)
#     LOGGER.debug('{}aim_constraint: {}'.format(SPACE, aim_constraint))

#     pm.delete(aim_constraint)

#     if parents_dict:
#         for child, parent in parents_dict.iteritems():
#             LOGGER.info(
#                 'Reparenting child {} to its previous parent {}...'.format(
#                     child, parent))
#             pm.parent(child, parent)

#     if is_joint:
#         LOGGER.debug("Resetting {}'s rotations...".format(item))
#         pm.makeIdentity(item, apply=True, t=False, r=True, s=False)
#     pm.select(stored_selection, replace=True)


@undoable
def create_3_points_plane(items):
    """create a polyplane from 3 given items."""

    # items = mc.ls(sl=True, fl=True)
    if not items:
        raise RuntimeError('Please provide 3 items.')
    if len(items) != 3:
        raise RuntimeError('Please provide 3 items.')

    for i, item in enumerate(items):
        if i == 0:
            matrix = mc.xform(item, q=True, ws=True, matrix=True)
            plane_tr, plane_shape = mc.polyPlane(sx=1, sy=1)
            mc.polyMergeVertex('{}.vtx[2:3]'.format(plane_tr),
                               alwaysMergeTwoVertices=True)
            mc.xform(plane_tr, ws=True, matrix=matrix)
        pos = mc.xform(item, q=True, ws=True, t=True)

        vertex = '{}.vtx[{}]'.format(plane_tr, i)
        mc.xform(vertex, ws=True, t=pos)

        LOGGER.info('{}: {}'.format(item, pos))
