import pymel.core as pm
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.connections import (
    get_input_connections, break_connections)


# from smks_core.src.maya import (get_input_connections,
#                                 break_connections)


def transfer_connection(previous_attr, new_attr):
    previous_attr.set(lock=False)
    input_connections = get_input_connections(previous_attr)
    for input_connection in input_connections:
        pm.connectAttr(input_connection, new_attr)
    break_connections(previous_attr)


def rig_aim_micro(connected_joint, center_item, up_item, base_name):
    LOGGER.info('Rigging connected_joint: {}.'.format(connected_joint))
    channels = 'tr'
    axes = 'xyz'
    connected_null = connected_joint.getParent()

    center_loc = pm.spaceLocator(n='{}_center_loc'.format(connected_joint))
    center_pos = pm.xform(center_item, q=True, ws=True, t=True)
    pm.xform(center_loc, ws=True, t=center_pos)

    matrix = pm.xform(connected_joint, q=True, ws=True, matrix=True)
    aim_loc = pm.spaceLocator(n='{}_aim_loc'.format(base_name))
    aim_null = pm.createNode('transform', n='{}_aim_null'.format(base_name))
    pm.parent(aim_loc, aim_null)
    pm.xform(aim_null, ws=True, matrix=matrix)

    for channel in channels:
        parent_attr = pm.Attribute('{}.{}'.format(connected_joint, channel))
        aim_loc_p_attr = pm.Attribute('{}.{}'.format(aim_loc, channel))
        transfer_connection(parent_attr, aim_loc_p_attr)

        for axis in axes:
            attr = pm.Attribute(
                '{}.{}{}'.format(connected_joint, channel, axis))
            aim_loc_attr = pm.Attribute(
                '{}.{}{}'.format(aim_loc, channel, axis))
            transfer_connection(attr, aim_loc_attr)

    pm.aimConstraint(aim_loc, center_loc, aimVector=(1, 0, 0),
                     upVector=(0, 1, 0), worldUpObject=up_item)
    pm.parent(connected_null, center_loc)


def run(items, center_item, base_name):
    LOGGER.info('Rigging {} items...'.format(len(items)))
    up_item = pm.spaceLocator(n='{}_up_loc'.format(base_name))
    up_pos = pm.xform(center_item, q=True, ws=True, t=True)
    up_offset = (0, 1, 0)
    up_pos = [a + b for a, b in zip(up_pos, up_offset)]
    pm.xform(up_item, ws=True, t=up_pos)

    for item in items:
        rig_aim_micro(item, center_item, up_item, base_name)
    LOGGER.info('Done.')
