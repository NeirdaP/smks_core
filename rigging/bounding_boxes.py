from smks_core.utils.python import logging_tools
import pymel.core as pm
from smks_core.utils.maya import bounding_boxes


SPACE = ' ' * 4


def draw_bounding_box(item, name='bounding_box#', degree=1):
    """
    Create a visible curve bounding box from item's EactWorldBoudingBox
    """
    LOGGER.info('Drawing faces:')
    bbox = bounding_boxes.get_item_bounding_box(item)
    minX, minY, minZ, maxX, maxY, maxZ = bbox
    points = [
        (minX, minY, minZ),
        (maxX, minY, minZ),
        (maxX, minY, maxZ),
        (minX, minY, maxZ),
        (minX, minY, minZ),
        (minX, maxY, minZ),
        (maxX, maxY, minZ),
        (maxX, maxY, maxZ),
        (minX, maxY, maxZ),
        (minX, maxY, minZ),
    ]

    for i in range(6):
        LOGGER.info('{}- {}'.format(SPACE, i))

    bbox_crv = pm.curve(
        d=degree,
        p=points,
        k=[i for i in range(len(points) + degree - 1)],
        n='{}_bbox_crv'.format(item))
    LOGGER.info('bbox_crv: {}'.format(bbox_crv))
