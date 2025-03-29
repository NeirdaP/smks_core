import pymel.core as pm

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.create import dag_node
from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_atomic_components
from smks_core.src.maya.nodes.xforms.joints.joints import mirror_joint

from smks_core.src.maya.rigging.xforms import get_lookat_matrix
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_UP_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_CONTROLLER)
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.pymel import (get_pivots_size,
                                                   get_pivots_center)


@undoable
def create_placed_clones(suffix='_old_loc', constraint=False):
    """
    Create a placed locator on each item from the selection
        Inspired from cometScripts
    :param suffix:
    :type suffix: str
    :param constraint:
    :type constraint: bool
    """

    selected_items = pm.ls(sl=True, long=True)
    for item in selected_items:
        short_name = item.split('|')[-1]
        new_locator = pm.spaceLocator(name=short_name + suffix)[0]
        if constraint:
            p_const = pm.parentConstraint(item, new_locator, mo=False)
            pm.select(clear=True)
            pm.delete(p_const)
        else:
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(new_locator, ws=True, matrix=matrix)
    pm.select(selected_items, replace=True)


def create_item_at_center(center=(0, 0, 0), aim_target_position=(), up_target_position=(),
                          aim_axis=DEFAULT_AIM_AXIS, up_axis=DEFAULT_UP_AXIS,
                          transform_type=DEFAULT_TRANSFORM_TYPE, shape_type='locator',
                          shape_preset=DEFAULT_CONTROLLER, name='centered_item#'):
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

    matrix = get_lookat_matrix(center,
                               aim_target_position,
                               up_target_position,
                               aim_axis=aim_axis,
                               up_axis=up_axis)
    new_node = dag_node(transform_type=transform_type,
                                                        shape_type=shape_type,
                                                        shape_preset=shape_preset,
                                                        matrix=matrix,
                                                        name=name)
    if transform_type not in TRANSFORM_TYPES:
        transform = new_node.getParent()
    else:
        transform = new_node
        jo_attr = f'{transform}.jo'
        if pm.objExists(jo_attr):
            for axis in 'xYz':
                jo_axis_attr = pm.PyNode(f'{jo_attr}{axis.lower()}')
                jo_axis_attr.set(k=True)
    item = pm.rename(transform, name)
    pm.xform(item, ws=True, translation=center)
    # if aim and up:
    #     LOGGER.warning('Aim and Up Functionality not yet implemented')
    return item


@undoable
def create_placed_item(items, transform_type=DEFAULT_TRANSFORM_TYPE,
                       shape_type='locator',
                       shape_preset=DEFAULT_TRANSFORM_TYPE,
                       aim_target_position=(),
                       up_target_position=(), local_axis:bool=True,
                       name='placed_item#',
                       naming_convention=DEFAULT_NAMING_CONVENTION,
                       item_type=DEFAULT_TRANSFORM_TYPE,
                       # suffix='',
                       ):
    """

    Args:
        items:
        transform_type:
        shape_type:
        shape_preset:
        aim_target_position:
        up_target_position:
        local_axis:
        name:
        naming_convention:
        item_type:

    Returns:

    """
    assert items, f'Expected items, got: {items}'

    # Convert Items into atomic_components
    atomic_components = get_atomic_components(items)
    if not atomic_components:
        raise RuntimeError(f'No atomic components could be found from items '
                           f'{items}')

    # Get Center from atomic_components
    center = get_pivots_center(atomic_components)

    item_name = naming_convention.get_name(name, item_type)

    # Create Placed Item
    placed_item = create_item_at_center(center=center,
                                        transform_type=transform_type,
                                        shape_type=shape_type,
                                        shape_preset=shape_preset,
                                        aim_target_position=aim_target_position,
                                        up_target_position=up_target_position,
                                        name=item_name)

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

    # maya.cmds.setAttr("{}.displayLocalAxis".format(placed_item), local_axis)
    placed_item.displayLocalAxis.set(local_axis)

    return placed_item


@undoable
def create_placed_items(items,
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
                        mirror_plane=(0, 0, 0),
                        min_size=0.001,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        item_type=DEFAULT_TRANSFORM_TYPE):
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
    placed_items = []
    center_positions = []
    up_positions = []
    radii = []
    default_base_name = 'placed_item#'
    renamed_placed_items = []
    assert items, f'Expected items, got: {items}'

    valid_items_types = (list, tuple)
    if not isinstance(items, valid_items_types):
        raise TypeError('Expected items argument of type {}, '
                        'got {}'.format(valid_items_types, type(items)))
    for i, item in enumerate(items):
        constraint_config = {'aimVector': aim_axis, 'upVector': up_axis}
        center_components = get_atomic_components(item)
        center = get_pivots_center(center_components)

        size = get_pivots_size(center_components)
        if size <= min_size and len(center_components) > 1:
            raise ValueError(f'Expected a size > {min_size}, got: {size} ('
                             f'from {len(center_components)} components).')

        up_objects = []
        up_target_position = ''

        if ups:
            n = i - 1
            if n in range(len(ups)):
                up_components = get_atomic_components(ups[n])
                up_target_position = get_pivots_center(up_components)

                if orient:
                    up_object = create_placed_item(
                        items=up_components,
                        transform_type=transform_type,
                        shape_type=shape_type,
                        shape_preset=shape_preset,
                        up_target_position=(),
                        local_axis=True,
                        name=f'tmp_up_{n}_loc',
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
        placed_item = create_placed_item(items=item,
                                         transform_type=transform_type,
                                         shape_type=shape_type,
                                         shape_preset=shape_preset,
                                         aim_target_position=(),
                                         up_target_position=up_target_position,
                                         local_axis=local_axis,
                                         name='{}_{}'.format(name, i + 1),
                                         naming_convention=naming_convention,
                                         item_type=item_type)
        radius = size if size else min_size
        radii.append(radius)
        if i:
            if orient:
                constraint = pm.aimConstraint(
                    placed_item, placed_items[-1], **constraint_config)
                pm.delete(constraint)
            if up_objects:
                pm.delete(up_objects)
            if auto_parent:
                pm.parent(placed_item, placed_items[-1])

        center_positions.append(center)
        up_positions.append(up_target_position)
        placed_items.append(placed_item)

    if transform_type == 'joint':
        pm.makeIdentity(placed_items[0], apply=True)
        placed_items[-1].jo.set(0, 0, 0)

        # Resize joints radius
        for i, item in enumerate(placed_items):
            radius = 1.0
            if radii:
                radius = radii[-1]
            if i in range(len(radii)):
                radius = radii[i]
            item.radius.set(radius)
    else:
        placed_items[-1].r.set(0, 0, 0)

    if mirror_plane:
        # Get items_to_mirror list
        items_to_mirror = []
        if auto_parent:
            # Only mirror the root item
            items_to_mirror.append(placed_items[0])
        else:
            # Mirror every item created
            items_to_mirror = list(placed_items)

        # Mirror items_to_mirror
        if items_to_mirror:
            placed_items.extend(mirror_joint(items_to_mirror,
                                             mirror_plane=mirror_plane))
    return placed_items


def create_replace_locators(source_items):
    """

    :param source_items:
    :type source_items:
    :return:
    :rtype:
    """
    for item in source_items:
        if not pm.objExists(item):
            continue
        for step in ['new', 'old']:
            pm.select(item, replace=True)
            create_placed_clones(suffix=f'_{step}_loc', constraint=True)
