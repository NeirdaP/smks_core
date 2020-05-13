import logging
from . import smart_bend
from ..utils.maya import bounding_boxes

SPACE = ' ' * 4


def run(meshes, ref_transform=None, base_name='c_teeth'):
    logging.info('meshes: {}'.format(meshes))

    dimensions = bounding_boxes.get_dimensions(meshes)
    logging.info('dimensions: {}'.format(dimensions))
    logging.info('dimensions.x: {}'.format(dimensions[0]))
    logging.info('dimensions.y: {}'.format(dimensions[1]))
    logging.info('dimensions.z: {}'.format(dimensions[2]))

    return smart_bend.run(
        meshes, ref_transform=ref_transform, base_name=base_name)
