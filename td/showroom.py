import pymel.core as pm
from smks_core.utils.maya import bounding_boxes, decorators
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


def get_camera():
    cameras = [
        c for c in pm.ls(cameras=True)
        if not pm.camera(c, q=True, startupCamera=True)]
    namespaced_cameras = []
    logging.debug('cameras:')
    for camera in cameras:
        logging.debug('{}- {}'.format(SPACE, camera))
        orthographic = camera.orthographic.get()
        logging.debug('{}orthographic: {}'.format(SPACE, orthographic))
        if camera.namespace() and not orthographic:
            logging.debug('{}appending camera: {}'.format(SPACE * 2, camera))
            namespaced_cameras.append(camera)

    if not namespaced_cameras:
        raise RuntimeError('No namespaced camera could be found.')

    camera = namespaced_cameras[0]
    if len(namespaced_cameras) > 1:

        logging.warning(
            'More than one namespaced camera has been found. Using only the '
            'first one ({})'.format(camera))
        for _ in namespaced_cameras:
            logging.warning('{}- {}'.format(SPACE, _))
    return camera


def set_key(item, frame, v=None, at=None, itt='flat', ott='step'):
    logging.info('Setting keyframe on item {}...'.format(item))
    logging.info('{}frame: {}'.format(SPACE, frame))
    logging.info('{}v: {}'.format(SPACE, v))
    logging.info('{}at: {}'.format(SPACE, at))
    logging.info('{}itt: {}'.format(SPACE, itt))
    logging.info('{}ott: {}'.format(SPACE, ott))
    keyframes = pm.setKeyframe(
        item, v=False, at='v', ott=ott, itt=itt, t=[frame, frame])
    logging.info('Set {} keyframe(s)'.format(keyframes))


def animate_camera(camera, items, first_frame=1.0):
    frame = first_frame
    # pm.setKeyframe(camera, ott='step', t=[frame, frame])
    pm.autoKeyframe(state=True)
    set_key(camera, first_frame)

    logging.info('Setting keyframes...')
    for i, item in enumerate(items):
        frame = first_frame + i
        logging.info('{}- {}'.format(SPACE, frame))
        set_key(item, first_frame, v=0, at='visibility')
        set_key(item, frame, v=1, at='visibility')
        set_key(item, frame + 1, v=0, at='visibility')
        pm.currentTime(frame)
        pm.select(item, r=True)
        pm.showHidden(item, above=True)
        pm.viewFit(camera)
        pm.refresh()
        set_key(camera, frame)


@decorators.undoable
def create_showroom():

    # Get items
    items = get_items()
    logging.info('items ({}):'.format(len(items)))
    for item in items:
        logging.info('{}- {}'.format(SPACE, item))

    # Get biggest items
    biggest_item = get_biggest_item(items)
    logging.info('biggest_item: {}'.format(biggest_item))

    # Get Camera
    camera = get_camera()
    logging.info('camera: {}'.format(camera))

    animate_camera(camera, items)
