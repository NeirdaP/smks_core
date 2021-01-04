import sys
import logging
import maya.cmds as mc
from smks_core.utils.python import math_tools
from smks_core.utils.maya import shapes as maya_shapes

SPACE = ' ' * 4


def get_b_box(item):
    if mc.objExists(item) == 0:
        raise NameError("Item '{}' doesn't exist.")

    b_box = mc.exactWorldBoundingBox(item)
    logging.debug("b_box: {}".format(b_box))
    return b_box


def get_shape_world_bounding_box(shape, world_mtx):
    box_min = mc.getAttr('{}.boundingBoxMin'.format(shape))[0]
    box_max = mc.getAttr('{}.boundingBoxMax'.format(shape))[0]
    logging.debug(box_min)
    logging.debug(box_max)
    corners = []
    for i in range(8):
        pos = [
            box_max[0] if (i & 1) else box_min[0],
            box_max[1] if ((i >> 1) & 1) else box_min[1],
            box_max[2] if ((i >> 2) & 1) else box_min[2],
        ]
        corners.append(pos)
    logging.debug('corners = \n')
    for c in corners:
        logging.debug('   {}'.format(c))
    logging.debug('world mtx = {}'.format(world_mtx))
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for pos in corners:
        world_pos = math_tools.mult_mtx_pos(mtx=world_mtx, pos=pos)
        for i in range(3):
            box_min[i] = min(box_min[i], world_pos[i])
            box_max[i] = max(box_max[i], world_pos[i])
    return box_min, box_max


def get_items_bounding_box(items):
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for item in items:
        world_mtx = mc.xform(item, query=True, matrix=True, ws=True)
        shapes = maya_shapes.get_shapes(item)
        for shape in shapes:
            shape_min, shape_max = get_shape_world_bounding_box(
                shape=shape,
                world_mtx=world_mtx)
            for i in range(3):
                box_min[i] = min(box_min[i], shape_min[i])
                box_max[i] = max(box_max[i], shape_max[i])
    return box_min + box_max


def get_node_dimensions(node):
    bbox = mc.exactWorldBoundingBox(node)
    box_min = bbox[:3]
    box_max = bbox[3:]
    return [abs(box_max[i] - box_min[i]) for i in range(3)]


def get_dimensions(items):
    for item in items:
        if mc.objExists(item) == 0:
            raise NameError("Item '{}' doesn't exist.".format(item))

    b_box = get_items_bounding_box(items)

    dimensions = []
    for i in range(3):
        logging.debug("i: {}".format(i))
        j = i + 3
        logging.debug("j: {}".format(j))
        dimensions.append(b_box[j] - b_box[i])

    logging.debug('dimensions: {}'.format(dimensions))
    return dimensions


def get_item_bounding_box(item):
    return get_items_bounding_box([item, ])
