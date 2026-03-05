# Maya - Mel
from maya import mel

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.dag.bounding_boxes import (get_node_dimensions, get_b_box,
                                                              get_bounding_box_center)
from smks_core.src.maya.decorators import undoable

# Local Relative Imports
from .utils import get_items_bounding_box


def get_root_node(item):
    prev_namespace = None
    for _parent in item.getAllParents():
        LOGGER.debug('{}- {}'.format(SPACE * 2, _parent))
        _namespace = _parent.namespace()
        LOGGER.debug('{}- {}'.format(SPACE * 3, _namespace))
        if not _namespace and prev_namespace:
            LOGGER.debug('{}first node without namespace: {}'.format(
                SPACE * 4, _parent))
            LOGGER.debug('root_node: {}'.format(_parent))
            return _parent
        prev_namespace = _namespace


def get_asset_info(item):
    asset_name, asset_id = str(item).split('|')
    return asset_name, asset_id


def get_size(item):
    size = get_node_dimensions(item)
    return size


def get_cube_root(value):
    return value ** (1. / 3.)


def set_key(item, frame, v=None, at=None, itt='flat', ott='step'):
    LOGGER.info('Setting keyframe on item {}...'.format(item))
    LOGGER.info('{}frame: {}'.format(SPACE, frame))
    LOGGER.info('{}v: {}'.format(SPACE, v))
    LOGGER.info('{}at: {}'.format(SPACE, at))
    LOGGER.info('{}itt: {}'.format(SPACE, itt))
    LOGGER.info('{}ott: {}'.format(SPACE, ott))
    kwargs = {'itt': itt, 'ott': ott, 't': [frame, frame]}
    if v is not None:
        kwargs['v'] = v
    if at is not None:
        kwargs['at'] = at
    LOGGER.info("pm.setKeyframe('{}', **{})".format(item, kwargs))

    if at:
        full_attr = '{}.{}'.format(item, at)
        connections = pm.listConnections(full_attr, s=True, d=False)
        for connection in connections:
            connection_type = connection.type()
            if 'animCurve' not in connection_type:
                raise RuntimeError(
                    'A connection of type {} already exists on attribute {}'
                    .format(connection_type, full_attr))
    keyframes = pm.setKeyframe(item, **kwargs)
    LOGGER.debug('Set {} keyframe(s)'.format(keyframes))


def set_cam_position(camera, item, margin_factor=1):
    bbox = get_b_box(item)
    position = [_ * margin_factor for _ in bbox[3:]]
    LOGGER.info("pm.xform('{}', ws=True, t={}".format(camera, position))
    pm.xform(camera, ws=True, t=position)


def set_aim_position(aim, item):
    bbox = get_items_bounding_box([item, ], include_shapes=False)
    center = get_bounding_box_center(bbox)
    LOGGER.info("pm.xform('{}', ws=True, t={}".format(aim, center))
    pm.xform(aim, ws=True, t=center)


def get_camera_aim(camera):
    connections = pm.listConnections(camera.rx)
    camera_aim = None
    for connection in connections:
        LOGGER.debug('{}- {} ({})'.format(
            SPACE, connection, type(connection)))
        if connection.type() == 'lookAt':
            camera_aim = list(set(pm.listConnections(connection.target)))

    if len(camera_aim) > 1:
        raise RuntimeError('More than one aim target has been found')
    return camera_aim[0]


def create_sys_camera():
    sys_cam_xform, sys_cam_shape = pm.camera(n='sys_camera')
    LOGGER.debug('sys_cam_xform: {}'.format(sys_cam_xform))
    LOGGER.debug('sys_cam_shape: {}'.format(sys_cam_shape))

    mel.eval('cameraMakeNode 2 "{}"'.format(sys_cam_xform))
    sys_aim = get_camera_aim(sys_cam_xform)

    return sys_cam_xform, sys_aim


def get_items(name_patterns=[]):
    items = pm.ls(name_patterns)

    LOGGER.debug('items ({}):'.format(len(items)))
    root_nodes = []
    for i, item in enumerate(items):
        LOGGER.debug('{}- {} {}'.format(SPACE, i, item))
        root_node = get_root_node(item)
        LOGGER.debug('{}root_node: {}'.format(SPACE * 2, root_node))

        asset_name, asset_id = get_asset_info(root_node)
        LOGGER.debug('{}asset_name: {}'.format(SPACE * 3, asset_name))
        LOGGER.debug('{}asset_id: {}'.format(SPACE * 3, asset_id))
        root_nodes.append(root_node)

    if not root_nodes:
        raise RuntimeError(
            'Unable to get root_nodes from name_patterns {}'.format(
                name_patterns))
    # if len(root_nodes) > 1:
    #     message = 'More than one root_node has been found:'
    #     for _ in root_nodes:
    #         message += '\n- {}'.format(_)
    #     raise RuntimeError(message)

    return root_nodes


def get_biggest_item(items):
    LOGGER.debug('items ({}):'.format(len(items)))
    volumes = []
    for i, item in enumerate(items):
        LOGGER.debug('{}- {} {}'.format(SPACE, i, item))

        size = get_size(item)
        LOGGER.debug('{}size: {}'.format(SPACE * 3, size))
        volume = 1.0
        for value in size:
            volume = volume * value
        LOGGER.debug('{}volume: {}'.format(SPACE * 3, volume))
        cube_root = get_cube_root(volume)
        LOGGER.debug('{}cube_root: {}'.format(SPACE * 3, cube_root))
        volumes.append(cube_root)

    max_volume = max(volumes)
    LOGGER.debug('max_volume: {}'.format(max_volume))
    index = volumes.index(max_volume)
    LOGGER.debug('index: {}'.format(index))
    biggest_item = items[index]
    LOGGER.debug('biggest_item: {}'.format(biggest_item))
    return biggest_item


def get_camera():
    cameras = [
        c for c in pm.ls(cameras=True)
        if not pm.camera(c, q=True, startupCamera=True)]
    namespaced_cameras = []
    LOGGER.debug('cameras:')
    for camera in cameras:
        LOGGER.debug('{}- {}'.format(SPACE, camera))
        orthographic = camera.orthographic.get()
        LOGGER.debug('{}orthographic: {}'.format(SPACE, orthographic))
        if camera.namespace() and not orthographic:
            LOGGER.debug('{}appending camera: {}'.format(SPACE * 2, camera))
            namespaced_cameras.append(camera)

    if not namespaced_cameras:
        raise RuntimeError('No namespaced camera could be found.')

    camera = namespaced_cameras[0]
    if len(namespaced_cameras) > 1:

        LOGGER.warning(
            'More than one namespaced camera has been found. Using only the '
            'first one ({})'.format(camera))
        for _ in namespaced_cameras:
            LOGGER.warning('{}- {}'.format(SPACE, _))
    return camera.getParent()


def fit_item(
        first_frame, frame, camera, sys_cam, sys_aim, item, biggest_item=None):
    # rig_bbox.draw_bounding_box(item)
    LOGGER.info('{}- {}'.format(SPACE, frame))

    # Animate item visibility
    set_key(item, first_frame, v=0, at='visibility')
    set_key(item, frame, v=1, at='visibility')
    set_key(item, frame + 1, v=0, at='visibility')

    camera_shape = camera.getShape()

    # Change current frame
    pm.currentTime(frame)

    # Define focus item to fit the view
    focus_item = biggest_item if biggest_item is not None else item
    pm.select(focus_item, r=True)
    pm.showHidden(focus_item, above=True)
    set_key(focus_item, first_frame, v=0, at='visibility')
    set_key(focus_item, frame, v=1, at='visibility')
    set_key(focus_item, frame + 1, v=0, at='visibility')

    # Mov Camera to boundning box corner
    set_cam_position(sys_cam, focus_item)
    set_aim_position(sys_aim, focus_item)

    # Fit the view on selected focus item
    sys_cam_shape = sys_cam.getShape()
    pm.viewFit(sys_cam_shape)
    pm.viewFit(sys_cam_shape)
    pm.refresh()

    # Key camera
    set_key(sys_cam, frame)

    # Apply sys_cam xform to camera
    pm.xform(camera, ws=True, matrix=pm.xform(
        sys_cam, q=True, ws=True, matrix=True))
    set_key(camera, frame)

    # Copy shape attributes' values
    shape_attrs = pm.listAttr(sys_cam_shape, k=True)
    for attr in shape_attrs:
        if attr == 'focalLength':
            LOGGER.info('{}attr: {}'.format(SPACE, attr))
            source_attr = '{}.{}'.format(sys_cam_shape, attr)
            dest_attr = '{}.{}'.format(camera_shape, attr)

            LOGGER.info("{}Getting source_attr's value from : {}".format(
                SPACE * 2, source_attr))
            value = pm.getAttr(source_attr)
            LOGGER.info('{}value: {}'.format(SPACE * 3, value))
            set_key(camera_shape, frame, v=value, at=attr)
            dest_value = pm.getAttr(dest_attr)
            LOGGER.info('{}dest_value: {}'.format(SPACE * 4, dest_value))


def animate_camera(
        camera, items, biggest_item, first_frame=1.0, biggest_ref_frame=False):

    frame = first_frame
    last_frame = len(items)
    pm.progressWindow(
        title='Creating Showroom',
        progress=frame, isInterruptable=True, maxValue=last_frame)

    if frame < pm.playbackOptions(q=True, minTime=True):
        pm.playbackOptions(min=frame)

    # pm.setKeyframe(camera, ott='step', t=[frame, frame])
    pm.autoKeyframe(state=True)
    set_key(camera, first_frame)

    sys_cam, sys_aim = create_sys_camera()
    for _ in (sys_cam, sys_aim):
        set_key(_, first_frame, v=0, at='translate')

    LOGGER.info('Setting keyframes...')
    for item in items:
        frame += 1
        pm.progressWindow(
            edit=True,
            progress=frame,
            status='Animating Camera on frame {}/{}'.format(frame, last_frame))
        fit_item(
            first_frame, frame, camera, sys_cam, sys_aim, item)
        if biggest_ref_frame:
            frame += 1
            fit_item(
                first_frame, frame, camera, sys_cam, sys_aim, item,
                biggest_item)

    # Define end_frame
    end_frame = frame + 1
    if end_frame > pm.playbackOptions(q=True, maxTime=True):
        pm.playbackOptions(max=end_frame)
    pm.currentTime(first_frame)
    pm.progressWindow(endProgress=1)


@undoable
def create_showroom(camera=None, items=None, name_patterns=[],
                    biggest_ref_frame=False):

    if items is None:
        # Get default items
        items = get_items(name_patterns=name_patterns)

    LOGGER.info('items ({}):'.format(len(items)))
    for item in items:
        LOGGER.info('{}- {}'.format(SPACE, item))
    if not items:
        raise RuntimeError('Please provide items')

    # Get biggest items
    biggest_item = get_biggest_item(items)
    LOGGER.info('biggest_item: {}'.format(biggest_item))

    if camera is None:
        # Get Default Camera
        camera = get_camera()
    LOGGER.info('camera: {}'.format(camera))

    animate_camera(camera, items, biggest_item,
                   biggest_ref_frame=biggest_ref_frame)
