import logging
import maya.cmds as mc
from smks_core.utils.maya import decorators


@decorators.undoable
def reorient_items(
        item, target, up_item=None,
        aim_axis=(1, 0, 0), up_axis=(0, 1, 0)):

    if not item:
        raise RuntimeError('item cannot be {}.'.format(
            item))
    if not target:
        raise RuntimeError('target cannot be {}.'.format(target))

    item_children = mc.listRelatives(item, c=True)
    if item_children:
        item_children = mc.parent(item_children, w=True)

    target_parent = None
    target_parents = mc.listRelatives(target, p=True)
    if target_parents:
        target_parent = target_parents[0]
        target = mc.parent(target, w=True)[0]

    logging.info('item: {}'.format(item))
    logging.info('target: {}'.format(target))

    # Set default aim and up settings
    settings = {'aimVector': aim_axis, 'upVector': up_axis}

    # If 3 items were provided for the reorient, the third item is considered
    # as an up object and settings dict is updated accordingly
    if up_item:
        logging.info('up_item: {}'.format(up_item))
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = up_item

    # Create constraint
    logging.info("mc.aimConstraint('{}', '{}', **{})".format(
        target, item, str(settings)))

    aim_constraint = mc.aimConstraint(
        target, item, **settings)
    logging.info('aim_constraint: {}'.format(aim_constraint))
    mc.delete(aim_constraint)

    if mc.objectType(item) == 'joint':
        logging.info(
            "Freezing joint ({})'s rotates...".format(item))
        mc.makeIdentity(item, apply=True, t=False, r=True, s=False)

    if item_children:
        item_children = mc.parent(item_children, item)

    if target_parent:
        target = mc.parent(target, target_parent)[0]

    logging.info(
        "Succesfully re-oriented '{}' toward '{}' on {} aim axis".format(
            item, target, aim_axis))
    return item


@decorators.undoable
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
            mc.polyMergeVertex(
                '{}.vtx[2:3]'.format(plane_tr), alwaysMergeTwoVertices=True)
            mc.xform(plane_tr, ws=True, matrix=matrix)
        pos = mc.xform(item, q=True, ws=True, t=True)

        vertex = '{}.vtx[{}]'.format(plane_tr, i)
        mc.xform(vertex, ws=True, t=pos)

        logging.info('{}: {}'.format(item, pos))
