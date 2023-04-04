import sys
from smks_core.logging import LOGGER
import pymel.core as pm
from smks_core.utils.python import math_tools
from smks_core.utils.maya import shapes as maya_shapes


def get_b_box(item):
    if pm.objExists(item) == 0:
        raise NameError("Item '{}' doesn't exist.".format(item))

    b_box = pm.exactWorldBoundingBox(item)
    LOGGER.debug("b_box: {}".format(b_box))
    return b_box


def get_shape_world_bounding_box(shape, world_mtx):
    # box_min = mc.getAttr('{}.boundingBoxMin'.format(shape))[0]
    # box_max = mc.getAttr('{}.boundingBoxMax'.format(shape))[0]
    box_min = shape.boundingBoxMin.get()
    box_max = shape.boundingBoxMax.get()
    LOGGER.info('box_min: {}'.format(box_min))
    LOGGER.info('box_max: {}'.format(box_max))
    corners = []
    for i in range(8):
        pos = [
            box_max[0] if (i & 1) else box_min[0],
            box_max[1] if ((i >> 1) & 1) else box_min[1],
            box_max[2] if ((i >> 2) & 1) else box_min[2],
        ]
        corners.append(pos)
    LOGGER.debug('corners = \n')
    for c in corners:
        LOGGER.debug('   {}'.format(c))
    LOGGER.debug('world mtx = {}'.format(world_mtx))
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for pos in corners:
        world_pos = math_tools.mult_mtx_pos(mtx=world_mtx, pos=pos)
        for i in range(3):
            box_min[i] = min(box_min[i], world_pos[i])
            box_max[i] = max(box_max[i], world_pos[i])
    return box_min, box_max


def get_items_bounding_box(items, include_shapes=True):
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for item in items:
        world_mtx = pm.xform(item, query=True, matrix=True, ws=True)
        if include_shapes:
            shapes = maya_shapes.get_shapes(item)
            for shape in shapes:
                shape_min, shape_max = get_shape_world_bounding_box(
                    shape=shape,
                    world_mtx=world_mtx)
                for i in range(3):
                    box_min[i] = min(box_min[i], shape_min[i])
                    box_max[i] = max(box_max[i], shape_max[i])
        else:
            world_pos = pm.xform(item, query=True, t=True, ws=True)
            for i in range(3):
                box_min[i] = min(box_min[i], world_pos[i])
                box_max[i] = max(box_max[i], world_pos[i])

    return box_min + box_max


def get_node_dimensions(node):
    bbox = get_b_box(node)
    box_min = bbox[:3]
    box_max = bbox[3:]
    return [abs(box_max[i] - box_min[i]) for i in range(3)]


def get_dimensions(items):
    for item in items:
        if pm.objExists(item) == 0:
            raise NameError("Item '{}' doesn't exist.".format(item))

    b_box = get_items_bounding_box(items)

    dimensions = []
    for i in range(3):
        LOGGER.debug("i: {}".format(i))
        j = i + 3
        LOGGER.debug("j: {}".format(j))
        dimensions.append(b_box[j] - b_box[i])

    LOGGER.debug('dimensions: {}'.format(dimensions))
    return dimensions


def get_item_bounding_box(item):
    bbox = get_items_bounding_box([item, ])
    LOGGER.info('bbox: {}'.format(bbox))
    return bbox


def get_bounding_box_center(item):
    # bbox = get_item_bounding_box(item)
    bbox = get_b_box(item)
    dimensions = get_node_dimensions(item)
    center = []
    for i in range(3):
        center.append(bbox[i] + dimensions[i] * .5)
    LOGGER.info('center: {}'.format(center))
    return center


def get_dimensions_from_joints(items):
    x_values = []
    y_values = []
    z_values = []
    dimensions = []
    for item in items:
        x_values.append(pm.xform(item, q=True, ws=True, t=True)[0])
        y_values.append(pm.xform(item, q=True, ws=True, t=True)[1])
        z_values.append(pm.xform(item, q=True, ws=True, t=True)[2])
    dimensions.append(max(x_values) - min(x_values))
    dimensions.append(max(y_values) - min(y_values))
    dimensions.append(max(z_values) - min(z_values))
    return dimensions

