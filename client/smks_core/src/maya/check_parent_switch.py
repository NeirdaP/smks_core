from maya import cmds


def check_parent_switch(item, ref_item):
    cmds.select(cl=True)

    master_items = get_parent_nulls(item)
    for i in master_items:
        item_to_snap = i
        mimic_xform(ref_item, item_to_snap)


def get_parent_nulls(item):
    parent_nulls = []

    # get parent null
    parent = cmds.listRelatives(item, p=True)[0]

    if not parent:
        raise RuntimeError('No parent found from item: {}'.format(item))

    input_connections = cmds.listConnections(parent, p=False, s=True)
    # logger.debug('{}input_connections:')
    # for input_connection in input_connections:
    #     logger.debug('{}  - {}'.format(input_connection))

    # get input_constraints
    input_constraints = []
    constraint_types = ['parentConstraint', 'orientConstraint',
                        'pointConstraint', 'scaleConstraint']
    for input_connection in input_connections:
        if cmds.objectType(input_connection) in constraint_types:
            if input_connection not in input_constraints:
                input_constraints.append(input_connection)

    for input_constraint in input_constraints:
        connections = cmds.listConnections(f'{input_constraint}.target')
        clean_connections = set(connections)
        for connection in clean_connections:
            if connection != input_constraint:
                parent_nulls.append(connection)
    return parent_nulls


def mimic_xform(source_transform, destination_transform):
    for channel in ['t', 'ro', 's']:
        # Translates
        ref_item_pos = get_xform(destination_transform, channel)
        set_xform(destination_transform, channel, ref_item_pos)
        get_xform(destination_transform, channel)

        # Rotates
        ref_item_rot = get_xform(destination_transform, 'ro')
        cmds.xform(destination_transform, ws=True, ro=ref_item_rot)
        get_xform(destination_transform, 'ro')

        # Scales
        ref_item_scl = get_xform(destination_transform, 's')
        cmds.xform(destination_transform, ws=True, s=ref_item_scl)
        get_xform(destination_transform, 's')


def get_xform(transform, xform_type):
    return cmds.xform(transform, **{'q': True, 'ws': True, xform_type: True})


def set_xform(transform, xform_type, values):
    return cmds.xform(transform, **{'ws': True, xform_type: values})
