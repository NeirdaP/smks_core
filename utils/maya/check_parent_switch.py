import logging
import maya.cmds


def check_parent_switch(item, ref_item):
    logger = logging.getLogger('check_parent_switch')
    logger.setLevel(logging.DEBUG)

    margin = '    '

    logger.debug('{}item: {}'.format(margin, item))
    logger.debug('{}ref_item: {}'.format(margin, ref_item))
    maya.cmds.select(cl=True)

    master_items = get_parent_nulls(item)
    for i in master_items:
        item_to_snap = i
        logger.debug('{}Mimicing {} xform...'.format(2 * margin, item_to_snap))
        mimic_xform(ref_item, item_to_snap)


def get_parent_nulls(item):
    logger = logging.getLogger('check_parent_switch')
    logger.setLevel(logging.DEBUG)
    margin = '    '

    parent_nulls = []

    # get parent null
    parent = maya.cmds.listRelatives(item, p=True)[0]
    logger.debug('{}parent: {}'.format(margin, parent))

    if not parent:
        raise RuntimeError('No parent found from item: {}'.format(item))

    input_connections = maya.cmds.listConnections(parent, p=False, s=True)
    # logger.debug('{}input_connections:')
    # for input_connection in input_connections:
    #     logger.debug('{}  - {}'.format(input_connection))

    # get input_constraints
    input_constraints = []
    constraint_types = [
        'parentConstraint',
        'orientConstraint',
        'pointConstraint',
        'scaleConstraint',
    ]
    for input_connection in input_connections:
        if maya.cmds.objectType(input_connection) in constraint_types:
            if input_connection not in input_constraints:
                input_constraints.append(input_connection)

    logger.debug('')
    logger.debug('{}input_constraints:'.format(margin))
    for input_constraint in input_constraints:
        logger.debug('{}- {}'.format(2 * margin, input_constraint))

        connections = maya.cmds.listConnections(
            '{}.target'.format(input_constraint))
        clean_connections = set(connections)
        for connection in clean_connections:
            if connection != input_constraint:
                logger.debug('{}connection: {}'.format(margin, connection))
                parent_nulls.append(connection)
    return parent_nulls


def mimic_xform(source_transform, destination_transform):
    logger = logging.getLogger('mimic_xform')
    logger.setLevel(logging.DEBUG)
    margin = '    '
    logger.debug('')
    logger.debug('source_transform: {}'.format(source_transform))
    logger.debug('destination_transform: {}'.format(destination_transform))

    logger.debug(
        "{}Aligning item: '{}' on source_transform '{}'..."
        .format(2 * margin, destination_transform, source_transform))

    for channel in ['t', 'ro', 's']:
        # Translates
        ref_item_pos = get_xform(destination_transform, channel)
        set_xform(destination_transform, channel, ref_item_pos)
        get_xform(destination_transform, channel)

        # Rotates
        logger.debug("")
        logger.debug("{}Rotates (before/after)...".format(2 * margin))
        ref_item_rot = get_xform(destination_transform, 'ro')
        maya.cmds.xform(destination_transform, ws=True, ro=ref_item_rot)
        get_xform(destination_transform, 'ro')

        # Scales
        logger.debug("")
        logger.debug("{}Scales (before/after)...".format(2 * margin))
        ref_item_scl = get_xform(destination_transform, 's')
        maya.cmds.xform(destination_transform, ws=True, s=ref_item_scl)
        get_xform(destination_transform, 's')
        logger.debug("")


def get_xform(transform, xform_type):
    logger = logging.getLogger('get_xform')
    logger.setLevel(logging.DEBUG)
    arguments = {
        'q': True,
        'ws': True,
        xform_type: True
    }
    xform = maya.cmds.xform(transform, **arguments)
    logger.debug('{}.{}: {}'.format(transform, xform_type, xform))
    return xform


def set_xform(transform, xform_type, values):
    logger = logging.getLogger('set_xform')
    logger.setLevel(logging.DEBUG)
    logger.debug('Setting {}.{}: {}...'.format(transform, xform_type, values))
    arguments = {
        'ws': True,
        xform_type: values
    }
    xform = maya.cmds.xform(transform, **arguments)
    return xform
