import logging
import traceback
import maya.cmds as mc
from smks_core.utils.maya import attributes, display, lib, xforms

SPACE = ' ' * 4

print 'GUIDES'


def get_chain_length(items):
    """
    return a float of the sum of the distances between each couple items on the
    given chain.
    """
    length = 0
    for i, item in enumerate(items):
        if i:
            logging.info(
                'getting length between {} and {}'.format(items[i - 1], item))
            segment_length = xforms.get_distance_between_items(
                items[i - 1], item)
            logging.info(
                '{}segment_length: {}'.format(SPACE, segment_length))
            length += segment_length
    return length


def get_aim_null(
        root_guide, tip_guide, guide_up,
        aim_axis=(1, 0, 0), up_axis=(0, 1, 0)):
    aim_null_name = root_guide.replace('_guide', '_aim_null')
    aim_null = mc.createNode('transform', n=aim_null_name)
    mc.aimConstraint(
        tip_guide, aim_null, w=1, aimVector=aim_axis,
        upVector=up_axis, worldUpType='object',
        worldUpObject=guide_up, mo=False)
    # matrix = mc.xform(root_guide, q=True, ws=True, matrix=True)
    # mc.xform(aim_null, ws=True, matrix=matrix)
    mc.parent(aim_null, root_guide, r=True)
    return aim_null


def set_inbetween(aim_null, guide, i, items, guides, smart_offset=False):
    length = get_chain_length(items)
    root_guide = guides[items[0]]
    tip_guide = guides[items[-1]]
    segments_amount = len(items) - 1
    display.set_color(guide, 'light blue')
    pt_const = mc.pointConstraint(root_guide, tip_guide, guide, mo=False)[0]
    logging.info('{}pt_const: {}'.format(SPACE * 3, pt_const))

    guide = mc.parent(guide, aim_null)[0]

    # Rig Slide
    if smart_offset:
        # Try to find to best offset to fit item's original position
        root_dist = get_chain_length(items[:i + 1])
        logging.info('{}root_dist: {}'.format(SPACE * 4, root_dist))

        tip_dist = get_chain_length(items[i:])
        logging.info('{}tip_dist: {}'.format(SPACE * 4, tip_dist))

        if (root_dist + tip_dist) > length:
            raise RuntimeError(
                'segment distances sum is longer than total length')
        root_ratio = root_dist / length
        # tip_ratio = tip_dist / length
    else:
        # default even offset
        root_ratio = i * (1.0 / segments_amount)
        # tip_ratio = (segments_amount - i) * (1.0 / segments_amount)

    slide_attr = attributes.add_attr(
        guide,
        attr_type='double', ln='slide', min_value=0,
        max_value=10, dv=root_ratio * 10)

    slide_pma = mc.createNode(
        'plusMinusAverage', n='{}_slide_pma'.format(guide))
    mc.setAttr('{}.operation'.format(slide_pma), 2)
    mc.setAttr('{}.input1D[0]'.format(slide_pma), 10)
    mc.connectAttr(slide_attr, '{}.input1D[1]'.format(slide_pma))
    slide_out_attr = '{}.output1D'.format(slide_pma)

    weight_aliases = mc.pointConstraint(pt_const, q=True, wal=True)
    logging.info('{}weight_aliases:'.format(SPACE * 4))
    for alias, attr in zip(weight_aliases, [slide_out_attr, slide_attr]):
        logging.info('{}- {}: {}'.format(SPACE * 5, alias, attr))
        mc.connectAttr(attr, '{}.{}'.format(pt_const, alias))

    # Rig Offsets
    # mc.connectAttr(slide_out_attr, '{}.tx'.format(guide))

    for attr_name, axis in (['offset', 'Y'], ['break_offset', 'Z']):
        offset_attr = attributes.add_attr(
            guide, attr_type='double', ln=attr_name)
        attr = '{}.offset{}'.format(pt_const, axis)
        mc.connectAttr(offset_attr, attr)
        mc.setAttr(attr, lock=True)


def remove_constraints(item):
    mc.delete(list(set(mc.listConnections(
        item, type='constraint', s=True, d=False))))


def guide_items(
        items,
        aim_axis=(1, 0, 0), up_axis=(0, 1, 0), radius=1.0,
        aim_target=None, smart_offset=False):

    mc.undoInfo(openChunk=True)
    try:
        if not items:
            raise RuntimeError('no jnts to guide provided.')

        if len(items) == 1:
            length = radius = 10
        else:
            length = get_chain_length(items)
        logging.info('length: {}'.format(length))

        nulls = {}
        guides = {}
        guide_ups = {}
        for i, item in enumerate(items):
            radius_attr = '{}.radius'.format(item)
            if mc.objExists(radius_attr):
                radius = mc.getAttr(radius_attr) * .5
            null = mc.createNode('transform', n='{}_guide_null'.format(item))
            guide, guide_sphere_node = mc.sphere(
                r=radius, n='{}_guide'.format(item))
            guide = mc.parent(guide, null)[0]
            display.set_color(guide, 'green')
            if i == 0:
                guide_up, guide_up_sphere_node = mc.sphere(
                    r=radius * 0.25, n='{}_guide_up'.format(item))
                guide_up = mc.parent(guide_up, guide)[0]
                display.set_color(guide_up, 'orange')
                up_offset = [_ * length for _ in up_axis]
                mc.setAttr('{}.t'.format(guide_up), *up_offset)
                # Share the same up for entire limb
                for sub_item in items:
                    guide_ups[sub_item] = guide_up

            matrix = mc.xform(item, q=True, ws=True, matrix=True)
            mc.xform(null, ws=True, matrix=matrix)
            mc.pointConstraint(guide, item, mo=False)[0]
            nulls[item] = null
            guides[item] = guide

        # Parent Guides
        logging.info('Parenting guides...')
        for item in items:
            logging.info('{}- {}'.format(SPACE, item))
            parent = mc.listRelatives(item, p=True)[0]
            logging.info('{}parent: {}'.format(SPACE * 2, parent))
            relatives = mc.listRelatives(item, c=True, type='transform')
            logging.info('{}relatives: {}'.format(SPACE * 2, relatives))
            if relatives:
                children = [
                    _ for _ in relatives
                    if mc.objectType(_) in lib.TRANSFORM_TYPES]
                logging.info('{}children: {}'.format(SPACE * 2, children))
            if parent in items:
                guide_parent = mc.parent(nulls.get(item), nulls.get(parent))
                logging.info('{}guide_parent: {}'.format(
                    SPACE * 2, guide_parent))
            if children:
                if aim_target in children:
                    raise RuntimeError(
                        'Please specify an aim_target that is not a direct'
                        ' to of item.')
                if len(children) == 1:
                    child = children[0]
                    child_guide = guides.get(child)
                    if child_guide:
                        item_aim_target = child_guide
                    else:
                        if aim_target:
                            item_aim_target = aim_target
                        else:
                            raise RuntimeError(
                                'Need either a single child or an aim target'
                                ' to perform aimConstraint and guide item {} '
                                'approprietly'.format(item))
                    logging.info('Getting guide up for {}'.format(child))
                    guide_up = guide_ups.get(item)
                    logging.info('{}guide_up: {}'.format(SPACE, guide_up))
                    mc.aimConstraint(
                        item_aim_target, item, w=1, aimVector=aim_axis,
                        upVector=up_axis, worldUpType='object',
                        worldUpObject=guide_up, mo=False)
                else:
                    raise RuntimeError(
                        'More than one child has been found. Please specify an'
                        'aim_target')
            else:
                if aim_target:
                    mc.aimConstraint(
                        aim_target, item, w=1, aimVector=aim_axis,
                        upVector=up_axis, worldUpType='object',
                        worldUpObject=guide_up, mo=False)

        # Constrain items
        logging.info('Constraining items...')
        root_guide = guides[items[0]]
        tip_guide = guides[items[-1]]
        aim_null = None
        for i, item in enumerate(items):
            logging.info('{}- {}'.format(SPACE, item))
            guide = guides.get(item)
            logging.info('{}guide: {}'.format(SPACE * 2, guide))
            if guide not in (root_guide, tip_guide):
                if not aim_null:
                    aim_null = get_aim_null(
                        root_guide, tip_guide, guide_up,
                        aim_axis=aim_axis, up_axis=up_axis)
                # set guide as an in between guide
                set_inbetween(
                    aim_null, guide, i, items, guides,
                    smart_offset=smart_offset)
    except Exception as e:
        mc.undoInfo(closeChunk=True)
        mc.undo()
        traceback.print_exc()
        raise e
    mc.undoInfo(closeChunk=True)


def guide_item(item, aim_target):
    guide_items([item], aim_target=aim_target)


def unguide_items(items):
    # remove constraints
    for item in items:
        remove_constraints(item)

    for item in items:
        mc.makeIdentity(item, apply=True, t=False, r=True, s=False)
