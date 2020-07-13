import logging
import maya.cmds
from smks_core.utils.maya import lib, scene, shapes, name as maya_name
from smks_core.utils.maya import xforms, joints
from . import create, shapes_lib_manager
# reload(lib)
# reload(scene)
# reload(shapes)
# reload(maya_name)
# reload(xforms)
# reload(joints)
# reload(shapes_lib_manager)

SPACE = ' ' * 4


def create_placed_clones(suffix='_old_loc', constraint=False):
    '''
        Create a placed locator on each item from the selection
        Inspired from cometScripts
    '''
    selected_items = maya.cmds.ls(sl=True, long=True)
    maya.cmds.undoInfo(openChunk=True)
    try:
        for item in selected_items:
            logging.debug('item: {}'.format(item))
            short_name = item.split('|')[-1]
            logging.debug('short_name: {}'.format(short_name))
            new_locator = maya.cmds.spaceLocator(name=short_name + suffix)[0]
            if constraint:
                p_const = maya.cmds.parentConstraint(
                    item, new_locator, mo=False)
                maya.cmds.select(clear=True)
                maya.cmds.delete(p_const)
            else:
                matrix = maya.cmds.xform(item, q=True, ws=True, matrix=True)
                maya.cmds.xform(new_locator, ws=True, matrix=matrix)
        maya.cmds.select(selected_items, replace=True)
    finally:
        maya.cmds.undoInfo(closeChunk=True)


def create_item_at_center(
        center=(0, 0, 0),
        aim=(),
        up=(),
        transform_type='transform',
        shape_type='locator',
        shape_preset=lib.TRANSFORM_TYPES[0],
        name='centered_item#'):

    matrix = xforms.get_lookat_matrix(
        center,
        aim,
        up,
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0))
    new_node = create.create_item(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        matrix=matrix,
        name=name)
    logging.debug('new_node: {}'.format(new_node))
    if transform_type not in lib.TRANSFORM_TYPES:
        transform = maya.cmds.listRelatives(new_node, parent=True)[0]
    else:
        transform = new_node
        if maya.cmds.objExists('{}.jo'.format(transform)):
            for axis in ('x', 'y', 'z'):
                maya.cmds.setAttr('{}.jo{}'.format(transform, axis), k=True)
    item = maya.cmds.rename(transform, name)
    logging.debug('item: {}'.format(item))

    logging.debug('Placing item {} at center {}...'.format(item, center))
    maya.cmds.xform(item, ws=True, translation=center)
    logging.debug(
        maya.cmds.xform(item, query=True, ws=True, translation=True))
    if aim and up:
        logging.warning('Aim and Up Functionnality not yet implemented')
    return item


def create_placed_item(
        items,
        transform_type='transform',
        shape_type='locator',
        shape_preset=lib.TRANSFORM_TYPES[0],
        aim=[],
        up=[],
        local_axis=True,
        name='placed_item#',
        suffix=''):

    maya.cmds.undoInfo(openChunk=True)

    logging.debug('items ({}):'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))
    if not items:
        raise RuntimeError('No items provided.')

    # Convert Items into atomic_components
    atomic_components = shapes.get_atomic_components(items)
    if not atomic_components:
        raise RuntimeError(
            'No atomic components could be found from items {}'.format(items))
    logging.debug('atomic_components ({}):'.format(len(atomic_components)))
    for vertex in atomic_components:
        logging.debug('{}- {}'.format(SPACE, vertex))

    # Get Center from atomic_components
    center = xforms.get_pivots_center(atomic_components)
    logging.debug('center: {}'.format(center))

    # Create Placed Item
    placed_item = create_item_at_center(
        center=center,
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        aim=aim,
        up=up,
        name=name)
    if transform_type == 'joint':
        # Set radius joint's from given item's bouding box
        bbox = maya.cmds.xform(
            atomic_components, q=True, ws=True, boundingBox=True)
        size = []
        for i in range(3):
            size.append(bbox[i + 3] - bbox[i])
        maya.cmds.setAttr('{}.radius'.format(placed_item), max(size))
    if suffix:
        placed_item = maya.cmds.rename(
            placed_item, '_'.join((placed_item, suffix)))
    logging.debug('placed_item: {}'.format(placed_item))

    maya.cmds.setAttr("{}.displayLocalAxis".format(placed_item), local_axis)

    maya.cmds.undoInfo(closeChunk=True)

    return placed_item


def create_placed_items(
        items,
        transform_type='transform',
        shape_type='locator',
        shape_preset=lib.TRANSFORM_TYPES[0],
        ups=[],
        orient=2,
        auto_parent=2,
        local_axis=True,
        name='',
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0),
        suffix='',
        mirror_plane=(0, 0, 0),
        min_size=0.1
):
    maya.cmds.undoInfo(openChunk=True)
    try:
        placed_items = []
        center_positions = []
        up_positions = []
        radii = []
        default_base_name = 'placed_item#'
        if items:
            for i, item in enumerate(items):
                constraint_config = {
                    'aimVector': aimVector, 'upVector': upVector}

                center_components = shapes.get_atomic_components(item)
                logging.debug(
                    'center_components ({}):'.format(len(center_components)))

                for component in center_components:
                    logging.debug('{}- {}'.format(SPACE, component))

                center = xforms.get_pivots_center(center_components)
                logging.debug('center: {}'.format(center))

                size = xforms.get_pivots_size(center_components)
                logging.debug('size: {}'.format(size))

                up_objects = []

                if 'up' not in locals():
                    up = ''
                if ups:
                    n = i - 1
                    if n in range(len(ups)):
                        logging.debug('ups[n]: {}'.format(ups[n]))

                        up_components = shapes.get_atomic_components(ups[n])
                        logging.debug(
                            'up_components ({}):'.format(len(up_components)))

                        for vertex in up_components:
                            logging.debug('{}- {}'.format(SPACE, vertex))

                        up = xforms.get_pivots_center(up_components)
                        logging.debug('up: {}'.format(up))

                        create_up_object = 1
                        if create_up_object:
                            up_object = create_placed_item(
                                items=up_components,
                                transform_type=transform_type,
                                shape_type=shape_type,
                                shape_preset=shape_preset,
                                up=[],
                                local_axis=True,
                                name='tmp_up_{}_loc'.format(n),
                                suffix='')
                            constraint_config['worldUpType'] = "object"
                            constraint_config['worldUpObject'] = up_object
                            up_objects.append(up_object)
                        else:
                            constraint_config['worldUpType'] = "vector"
                            constraint_config['worldUpVector'] = up

                if not name:
                    name = str(default_base_name)
                placed_item = create_placed_item(
                    items=item,
                    transform_type=transform_type,
                    shape_type=shape_type,
                    shape_preset=shape_preset,
                    up=up,
                    local_axis=local_axis,
                    name='{}_{}'.format(name, i + 1),
                    suffix='')
                # radius = sys.float_info.max
                if size:
                    radius = size
                else:
                    radius = min_size
                if i:
                    radii.append(radius)

                    if orient > 0:
                        logging.debug('Creating aimConstraint...')
                        logging.debug(
                            'placed_item ({}):'.format(placed_item))
                        logging.debug(
                            'placed_items[-1] ({}):'.format(placed_items[-1]))
                        logging.debug(
                            'constraint_config ({}):'.format(
                                constraint_config))
                        constraint = maya.cmds.aimConstraint(
                            placed_item, placed_items[-1], **constraint_config)
                        maya.cmds.delete(constraint)
                        if up_objects:
                            maya.cmds.delete(up_objects)
                    if auto_parent:
                        maya.cmds.parent(placed_item, placed_items[-1])

                center_positions.append(center)
                up_positions.append(up)
                placed_items.append(placed_item)

            if transform_type == 'joint':
                maya.cmds.makeIdentity(placed_items[0], apply=True)
                maya.cmds.setAttr('{}.jo'.format(placed_items[-1]), 0, 0, 0)

                # Resize joints radius
                for i, item in enumerate(placed_items):
                    radius = 1.0
                    if radii:
                        radius = radii[-1]
                    if i in range(len(radii)):
                        radius = radii[i]
                    logging.debug('item: {} (radius: {})'.format(item, radius))
                    maya.cmds.setAttr('{}.radius'.format(item), radius)
            else:
                maya.cmds.setAttr('{}.r'.format(placed_items[-1]), 0, 0, 0)
            logging.debug('placed_items: {}'.format(placed_items))

            renamed_placed_items = []
            if suffix:
                for placed_item in placed_items:
                    renamed_placed_item = maya.cmds.rename(
                        placed_item, '_'.join((placed_item, suffix)))
                    renamed_placed_items.append(renamed_placed_item)
            else:
                renamed_placed_items = list(placed_items)
            logging.debug(
                'renamed_placed_items: {}'.format(renamed_placed_items))

            if mirror_plane:
                logging.debug('{}auto_mirror is ON.'.format(SPACE))

                # Get items_to_mirror list
                logging.debug('{}Getting items_to_mirror...'.format(SPACE * 2))
                items_to_mirror = []
                if auto_parent:
                    logging.debug('{}auto_parent is ON.'.format(SPACE * 2))
                    # Only mirror the root item
                    logging.debug(
                        '{}renamed_placed_items[0]: {}'.format(
                            SPACE * 3, renamed_placed_items[0]))
                    items_to_mirror.append(renamed_placed_items[0])
                    logging.debug(
                        '{}items_to_mirror[0]: {}'.format(
                            SPACE * 3, items_to_mirror[0]))
                else:
                    # Mirror every item created
                    items_to_mirror = list(renamed_placed_items)
                logging.debug('{}items_to_mirror:'.format(SPACE * 2))
                for item in items_to_mirror:
                    logging.debug('{}- {}'.format(SPACE * 3, item))

                # Mirror items_to_mirror
                logging.debug(
                    '{}Mirroring items_to_mirror...'.format(SPACE * 2))
                for item in items_to_mirror:
                    renamed_placed_items.extend(
                        joints.mirror_joint(
                            items_to_mirror, mirror_plane=(mirror_plane)))

            logging.debug(
                'renamed_placed_items: {}'.format(renamed_placed_items))
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return renamed_placed_items


def create_replace_locators(source_items):
    for item in source_items:
        if not maya.cmds.objExists(item):
            logging.debug('item {} does not exist'.format(item))
            continue
        for step in ['new', 'old']:
            maya.cmds.select(item, replace=True)
            create_placed_clones(
                suffix='_{}_loc'.format(step), constraint=True)
