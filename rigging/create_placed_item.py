from smks_core.logging import LOGGER, SPACE
import pymel.core as pm
from smks_core.utils.maya import decorators
from smks_core.utils.maya import joints
from smks_core.utils.maya import TRANSFORM_TYPES
from smks_core.utils.maya import shapes
from smks_core.utils.maya.xforms import get_pivots_center
from smks_core.utils.maya.xforms import get_pivots_size
from smks_core.rigging.xforms import get_lookat_matrix
from smks_core.rigging.create import abstract
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_AIM_AXIS
from smks_core.rigging import DEFAULT_UP_AXIS
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


@decorators.undoable
def create_placed_clones(suffix='_old_loc', constraint=False):
    """
    Create a placed locator on each item from the selection
        Inspired from cometScripts
    :param suffix:
    :type suffix: str
    :param constraint:
    :type constraint: bool
    """

    selected_items = pm.ls(sl=True, int=True)
    for item in selected_items:
        LOGGER.debug('item: {}'.format(item))
        short_name = item.split('|')[-1]
        LOGGER.debug('short_name: {}'.format(short_name))
        new_locator = pm.spaceLocator(name=short_name + suffix)[0]
        if constraint:
            p_const = pm.parentConstraint(
                item, new_locator, mo=False)
            pm.select(clear=True)
            pm.delete(p_const)
        else:
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(new_locator, ws=True, matrix=matrix)
    pm.select(selected_items, replace=True)


def create_item_at_center(
        center=(0, 0, 0),
        aim_target_position=(),
        up_target_position=(),
        aim_axis=DEFAULT_AIM_AXIS,
        up_axis=DEFAULT_UP_AXIS,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type='locator',
        shape_preset=DEFAULT_CONTROLLER,
        name='centered_item#'):
    """

    :param center:
    :type center:
    :param aim_target_position:
    :type aim_target_position:
    :param up_target_position:
    :type up_target_position:
    :param aim_axis:
    :type aim_axis:
    :param up_axis:
    :type up_axis:
    :param transform_type:
    :type transform_type:
    :param shape_type:
    :type shape_type:
    :param shape_preset:
    :type shape_preset:
    :param name:
    :type name:
    :return:
    :rtype:
    """

    matrix = get_lookat_matrix(
        center,
        aim_target_position,
        up_target_position,
        aim_axis=aim_axis,
        up_axis=up_axis,
    )
    new_node = abstract.dag_node(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        matrix=matrix,
        name=name)
    LOGGER.debug('new_node: {}'.format(new_node))
    LOGGER.debug('transform_type: {}'.format(transform_type))
    if transform_type not in TRANSFORM_TYPES:
        transform = new_node.getParent()
    else:
        transform = new_node
        jo_attr = '{}.{}'.format(transform, 'jo')
        if pm.objExists(jo_attr):
            for axis in 'xYz':
                jo_axis_attr = pm.Attribute(
                    '{}.{}'.format(transform, 'jo', axis))
                jo_axis_attr.set(k=True)
    item = pm.rename(transform, name)
    LOGGER.debug('item: {}'.format(item))

    LOGGER.debug('Placing item {} at center {}...'.format(item, center))
    pm.xform(item, ws=True, translation=center)
    LOGGER.debug(pm.xform(item, query=True, ws=True, translation=True))
    # if aim and up:
    #     LOGGER.warning('Aim and Up Functionnality not yet implemented')
    return item


@decorators.undoable
def create_placed_item(
        items,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type='locator',
        shape_preset=DEFAULT_TRANSFORM_TYPE,
        aim_target_position=(),
        up_target_position=(),
        local_axis=True,
        name='placed_item#',
        naming_convention=DEFAULT_NAMING_CONVENTION,
        item_type=DEFAULT_TRANSFORM_TYPE,
        # suffix='',
):
    """

    :param items:
    :type items:
    :param transform_type:
    :type transform_type:
    :param shape_type:
    :type shape_type:
    :param shape_preset:
    :type shape_preset:
    :param aim_target_position:
    :type aim_target_position:
    :param up_target_position:
    :type up_target_position:
    :param local_axis:
    :type local_axis:
    :param name:
    :type name:
    :param naming_convention:
    :type naming_convention:
    :param item_type:
    :type item_type:
    :return:
    :rtype:
    """
    LOGGER.debug('items ({}):'.format(len(items)))
    LOGGER.info('item_type: {}'.format(item_type))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
    if not items:
        raise RuntimeError('No items provided.')

    LOGGER.debug('transform_type: {}'.format(transform_type))

    # Convert Items into atomic_components
    atomic_components = shapes.get_atomic_components(items)
    if not atomic_components:
        raise RuntimeError(
            'No atomic components could be found from items {}'.format(items))
    LOGGER.debug('atomic_components ({}):'.format(len(atomic_components)))
    for vertex in atomic_components:
        LOGGER.debug('{}- {}'.format(SPACE, vertex))

    # Get Center from atomic_components
    center = get_pivots_center(atomic_components)
    LOGGER.debug('center: {}'.format(center))

    item_name = naming_convention.get_name(name, item_type)
    LOGGER.info('item_name: {}'.format(item_name))

    # Create Placed Item
    placed_item = create_item_at_center(
        center=center,
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        aim_target_position=aim_target_position,
        up_target_position=up_target_position,
        name=item_name,
    )

    if transform_type == 'joint':
        # Set radius joint's from given item's bouding box
        # str_atomic_components = [str(_) for _ in atomic_components]
        # bbox = mc.xform(
        #     str_atomic_components, q=True, ws=True, boundingBox=True)
        bbox = pm.exactWorldBoundingBox(atomic_components)
        size = []
        for i in range(3):
            size.append(bbox[i + 3] - bbox[i])
        # maya.cmds.setAttr('{}.radius'.format(placed_item), max(size))
        placed_item.radius.set(max(size))
    # if suffix:
    #     placed_item = pm.rename(
    #         placed_item, '_'.join((placed_item, suffix)))
    LOGGER.debug('placed_item: {}'.format(placed_item))

    # maya.cmds.setAttr("{}.displayLocalAxis".format(placed_item), local_axis)
    placed_item.displayLocalAxis.set(local_axis)

    return placed_item


@decorators.undoable
def create_placed_items(
        items,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type='locator',
        shape_preset=DEFAULT_TRANSFORM_TYPE,
        ups=[],
        orient=2,
        auto_parent=2,
        local_axis=True,
        name='',
        aim_axis=(1, 0, 0),
        up_axis=(0, 1, 0),
        # suffix='',
        mirror_plane=(0, 0, 0),
        min_size=0.1,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        item_type=DEFAULT_TRANSFORM_TYPE,
):
    """

    :param items:
    :type items:
    :param transform_type:
    :type transform_type:
    :param shape_type:
    :type shape_type:
    :param shape_preset:
    :type shape_preset:
    :param ups:
    :type ups:
    :param orient:
    :type orient:
    :param auto_parent:
    :type auto_parent:
    :param local_axis:
    :type local_axis:
    :param name:
    :type name:
    :param aim_axis:
    :type aim_axis:
    :param up_axis:
    :type up_axis:
    :param mirror_plane:
    :type mirror_plane:
    :param min_size:
    :type min_size:
    :param naming_convention:
    :type naming_convention:
    :param item_type:
    :type item_type:
    :return:
    :rtype:
    """
    LOGGER.info('item_type: {}'.format(item_type))
    LOGGER.info('mirror_plane: {}'.format(mirror_plane))
    placed_items = []
    center_positions = []
    up_positions = []
    radii = []
    default_base_name = 'placed_item#'
    renamed_placed_items = []
    if items:
        for i, item in enumerate(items):
            constraint_config = {'aimVector': aim_axis, 'upVector': up_axis}

            center_components = shapes.get_atomic_components(item)
            LOGGER.debug(
                'center_components ({}):'.format(len(center_components)))

            for component in center_components:
                LOGGER.debug('{}- {}'.format(SPACE, component))

            center = get_pivots_center(center_components)
            LOGGER.debug('center: {}'.format(center))

            size = get_pivots_size(center_components)
            LOGGER.debug('size: {}'.format(size))

            up_objects = []
            up_target_position = ''
            # if 'up_target_position' not in locals():
            #     up_target_position = ''
            if ups:
                n = i - 1
                if n in range(len(ups)):
                    LOGGER.debug('ups[n]: {}'.format(ups[n]))

                    up_components = shapes.get_atomic_components(ups[n])
                    LOGGER.debug(
                        'up_components ({}):'.format(len(up_components)))

                    for vertex in up_components:
                        LOGGER.debug('{}- {}'.format(SPACE, vertex))

                    up_target_position = get_pivots_center(up_components)
                    LOGGER.debug('up_target_position: {}'.format(
                        up_target_position))

                    if orient:
                        up_object = create_placed_item(
                            items=up_components,
                            transform_type=transform_type,
                            shape_type=shape_type,
                            shape_preset=shape_preset,
                            up_target_position=(),
                            local_axis=True,
                            name='tmp_up_{}_loc'.format(n),
                            naming_convention=naming_convention,
                            item_type=item_type,
                        )
                        constraint_config['worldUpType'] = "object"
                        constraint_config['worldUpObject'] = up_object
                        up_objects.append(up_object)
                    else:
                        constraint_config['worldUpType'] = "vector"
                        constraint_config['worldUpVector'] = up_target_position

            if not name:
                name = str(default_base_name)

            pm.select(clear=True)
            placed_item = create_placed_item(
                items=item,
                transform_type=transform_type,
                shape_type=shape_type,
                shape_preset=shape_preset,
                aim_target_position=(),
                up_target_position=up_target_position,
                local_axis=local_axis,
                name='{}_{}'.format(name, i + 1),
                naming_convention=naming_convention,
                item_type=item_type,
            )
            # radius = sys.float_info.max
            if size:
                radius = size
            else:
                radius = min_size
            if i:
                radii.append(radius)

                if orient:
                    LOGGER.info('Creating aimConstraint...')
                    LOGGER.info(
                        'placed_item ({}):'.format(placed_item))
                    LOGGER.info(
                        'placed_items[-1] ({}):'.format(placed_items[-1]))
                    LOGGER.info(
                        'constraint_config ({}):'.format(
                            constraint_config))
                    constraint = pm.aimConstraint(
                        placed_item, placed_items[-1], **constraint_config)
                    pm.delete(constraint)

                LOGGER.info('up_objects: {}'.format(up_objects))
                if up_objects:
                    LOGGER.info('Deleting {} up_objects...'.format(
                        len(up_objects)))
                    pm.delete(up_objects)
                if auto_parent:
                    LOGGER.info('Auto Parenting {} placed items...'.format(
                        len(placed_items)))
                    pm.parent(placed_item, placed_items[-1])

            center_positions.append(center)
            up_positions.append(up_target_position)
            placed_items.append(placed_item)

        if transform_type == 'joint':
            pm.makeIdentity(placed_items[0], apply=True)
            # maya.cmds.setAttr('{}.jo'.format(placed_items[-1]), 0, 0, 0)
            placed_items[-1].jo.set(0, 0, 0)

            # Resize joints radius
            for i, item in enumerate(placed_items):
                radius = 1.0
                if radii:
                    radius = radii[-1]
                if i in range(len(radii)):
                    radius = radii[i]
                LOGGER.debug('item: {} (radius: {})'.format(item, radius))
                # maya.cmds.setAttr('{}.radius'.format(item), radius)
                item.radius.set(radius)
        else:
            # maya.cmds.setAttr('{}.r'.format(placed_items[-1]), 0, 0, 0)
            placed_items[-1].r.set(0, 0, 0)
        LOGGER.debug('placed_items: {}'.format(placed_items))
        if not mirror_plane:
            return placed_items

        # if suffix:
        #     for placed_item in placed_items:
        #         renamed_placed_item = pm.rename(
        #             placed_item, '_'.join((placed_item, suffix)))
        #         renamed_placed_items.append(renamed_placed_item)
        # else:
        #     renamed_placed_items = list(placed_items)
        LOGGER.debug('renamed_placed_items: {}'.format(renamed_placed_items))

        if mirror_plane:
            LOGGER.debug('{}mirror_plane is set to: {}.'.format(
                SPACE, mirror_plane))

            # Get items_to_mirror list
            LOGGER.debug('{}Getting items_to_mirror...'.format(SPACE * 2))
            items_to_mirror = []
            if auto_parent:
                LOGGER.debug('{}auto_parent is ON.'.format(SPACE * 2))
                # Only mirror the root item
                LOGGER.debug('{}renamed_placed_items[0]: {}'.format(
                    SPACE * 3, renamed_placed_items[0]))
                items_to_mirror.append(renamed_placed_items[0])
                LOGGER.debug('{}items_to_mirror[0]: {}'.format(
                    SPACE * 3, items_to_mirror[0]))
            else:
                # Mirror every item created
                items_to_mirror = list(renamed_placed_items)
            LOGGER.debug('{}items_to_mirror:'.format(SPACE * 2))
            for item in items_to_mirror:
                LOGGER.debug('{}- {}'.format(SPACE * 3, item))

            # Mirror items_to_mirror
            LOGGER.debug('{}Mirroring items_to_mirror...'.format(SPACE * 2))
            for item in items_to_mirror:
                renamed_placed_items.extend(
                    joints.mirror_joint(
                        items_to_mirror, mirror_plane=(mirror_plane)))

        LOGGER.debug('renamed_placed_items: {}'.format(renamed_placed_items))
        return renamed_placed_items


def create_replace_locators(source_items):
    """

    :param source_items:
    :type source_items:
    :return:
    :rtype:
    """
    for item in source_items:
        if not pm.objExists(item):
            LOGGER.debug('item {} does not exist'.format(item))
            continue
        for step in ['new', 'old']:
            pm.select(item, replace=True)
            create_placed_clones(
                suffix='_{}_loc'.format(step), constraint=True)
