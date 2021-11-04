from smks_core.utils.python import logging_tools
from . import smart_bend
from ..utils.maya import bounding_boxes

SPACE = ' ' * 4


def run(meshes, ref_transform=None, base_name='c_teeth'):
    LOGGER.debug('meshes: {}'.format(meshes))

    dimensions = bounding_boxes.get_dimensions(meshes)
    LOGGER.debug('dimensions: {}'.format(dimensions))
    LOGGER.debug('dimensions.x: {}'.format(dimensions[0]))
    LOGGER.debug('dimensions.y: {}'.format(dimensions[1]))
    LOGGER.debug('dimensions.z: {}'.format(dimensions[2]))

    return smart_bend.run(
        meshes, ref_transform=ref_transform, base_name=base_name)
