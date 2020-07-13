import logging
from . import smart_bend
from ..utils.maya import bounding_boxes

SPACE = ' ' * 4


def run(meshes, ref_transform=None, base_name='c_teeth'):
    logging.debug('meshes: {}'.format(meshes))

    dimensions = bounding_boxes.get_dimensions(meshes)
    logging.debug('dimensions: {}'.format(dimensions))
    logging.debug('dimensions.x: {}'.format(dimensions[0]))
    logging.debug('dimensions.y: {}'.format(dimensions[1]))
    logging.debug('dimensions.z: {}'.format(dimensions[2]))

    return smart_bend.run(
        meshes, ref_transform=ref_transform, base_name=base_name)
