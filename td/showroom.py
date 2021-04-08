import pymel.core as pm
from smks_core.utils.maya import bounding_boxes
import logging

SPACE = ' ' * 4


def get_items():
    items = pm.ls('*:*position_anim')
    return items


def get_root_node(item):
    prev_namespace = None
    for _parent in item.getAllParents():
        logging.debug('{}- {}'.format(SPACE * 2, _parent))
        _namespace = _parent.namespace()
        logging.debug('{}- {}'.format(SPACE * 3, _namespace))
        if not _namespace and prev_namespace:
            logging.debug('{}first node without namespace: {}'.format(
                SPACE * 4, _parent))
            logging.debug('root_node: {}'.format(_parent))
            return _parent
        prev_namespace = _namespace


def get_asset_info(item):
    asset_name, asset_id = str(item).split('|')
    return asset_name, asset_id


def get_size(item):
    size = bounding_boxes.get_node_dimensions(item)
    return size


def get_cube_root(value):
    return value ** (1. / 3.)


def get_biggest_item(items):
    logging.debug('items ({}):'.format(len(items)))
    volumes = []
    for i, item in enumerate(items):
        logging.debug('{}- {} {}'.format(SPACE, i, item))
        root_node = get_root_node(item)
        logging.debug('{}root_node: {}'.format(SPACE * 2, root_node))
        asset_name, asset_id = get_asset_info(root_node)
        logging.debug('{}asset_name: {}'.format(SPACE * 3, asset_name))
        logging.debug('{}asset_id: {}'.format(SPACE * 3, asset_id))
        size = get_size(root_node)
        logging.debug('{}size: {}'.format(SPACE * 3, size))
        volume = 1.0
        for value in size:
            volume = volume * value
        logging.debug('{}volume: {}'.format(SPACE * 3, volume))
        cube_root = get_cube_root(volume)
        logging.debug('{}cube_root: {}'.format(SPACE * 3, cube_root))
        volumes.append(cube_root)

    max_volume = max(volumes)
    logging.debug('max_volume: {}'.format(max_volume))
    index = volumes.index(max_volume)
    logging.debug('index: {}'.format(index))
    biggest_item = items[index]
    logging.debug('biggest_item: {}'.format(biggest_item))
    return biggest_item


def create_showroom():
    items = get_items()
    logging.info('items ({}):'.format(len(items)))
    for item in items:
        logging.info('{}- {}'.format(SPACE, item))

    biggest_item = get_biggest_item(items)
    logging.info('biggest_item: {}'.format(biggest_item))
