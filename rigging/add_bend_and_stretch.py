import logging
import maya.cmds as mc
from smks_core.utils.maya import attributes, joints, maya_qt
from smks_core.rigging import create, rig_tools
from smks_core.rigging import skin_proxy


SPACE = ' ' * 4


def _get_split_name(base_name, split):
    name_parts = base_name.split('_')
    skin_index = name_parts.index('skin')
    name_parts.insert(skin_index, unicode(split))
    return '_'.join(name_parts)


def _get_chain_length(chain_items, indent=0):
    length = 0
    for i, item in enumerate(chain_items):
        if i:
            translate = mc.xform(item, q=True, r=True, t=True)
            logging.info(
                '{}translate: {}'.format(SPACE * (indent + 1), translate))
            length += translate[0]
    logging.info('{}length: {}'.format(SPACE * indent, length))
    return length


def _add_splits(chain_items, splits, chain_length, base_name, indent=0):
    # Get max dist from chain length

    logging.info('splits: {}'.format(splits))
    segment_length = float(chain_length) / float(splits)
    logging.info('{}segment_length: {}'.format(SPACE * indent, segment_length))
    chain_root = chain_items[0]
    chain_end = chain_items[-1]
    split_joints = []
    split_joints.append(chain_root)
    for split in range(splits):
        split_name = _get_split_name(base_name, split + 1)
        split_joint = mc.duplicate(chain_items[0], po=True, n=split_name)[0]
        if split:
            split_joint = mc.parent(split_joint, split_joints[-1])[0]
        else:
            split_joint = mc.parent(split_joint, chain_root)[0]
        mc.setAttr('.'.join([split_joint, 'tx']), segment_length)
        split_joints.append(split_joint)
    split_joints.append(mc.parent(chain_end, split_joints[-1])[0])
    return split_joints


def _create_squash_set_range(squash_leader_attr, chain_length, base_name):
    set_range = mc.createNode(
        'setRange',
        name='_'.join((base_name, 'squash', 'and', 'stretch', 'setRange')))

    # Setting the range from - length (oldMinX) to + length (oldMaxX)
    # which makes a total of 2 lengths (maxX)
    #  Squash will be inefective passed 2 length
    settings = (
        ('oldMinX', -chain_length),
        ('oldMaxX', chain_length),
        ('minX', 0),
        ('maxX', 2),
    )
    for attr, value in settings:
        logging.debug(
            'Setting {}.{} to value {}...'
            .format(set_range, attr, value))
        mc.setAttr('.'.join((set_range, attr)), value)
    connections = (
        (
            squash_leader_attr,
            '.'.join((set_range, 'valueX'))
        ),
    )
    for source, dest in connections:
        logging.debug('Connecting {} --> {}...'.format(source, dest))
        mc.connectAttr(source, dest)
    return set_range


def _get_mult_name(channel, base_name):
    particle = 'bend_{}'.format(channel)
    if channel == 'x':
        particle = 'twist'
    return '_'.join([base_name, particle, 'ratio', 'mult'])


def _create_ratio_nodes(controller, null, base_name):
    ratio_nodes = {}
    bend_ratio_attr = attributes.add_attr(null, 'double', 'bendRatio', dv=1)
    twist_ratio_attr = attributes.add_attr(null, 'double', 'twistRatio', dv=1)
    for channel in 'xyz':
        ratio_mult = mc.createNode('multDoubleLinear', name=_get_mult_name(
            channel, base_name))
        trans = 't{}'.format(channel)
        twist = 'r{}'.format(channel)
        if channel in 'yz':
            connections = ('.'.join((controller, trans)), bend_ratio_attr)
            ratio_nodes[trans] = ratio_mult
        else:
            connections = ('.'.join((controller, twist)), twist_ratio_attr)
            ratio_nodes[twist] = ratio_mult
        for i, source in enumerate(connections):
            dest = '{}.input{}'.format(ratio_mult, (i + 1))
            logging.info('Connecting {} --> {}...'.format(source, dest))
            mc.connectAttr(source, dest)
    return ratio_nodes


def _create_controller(chain_length, chain_main_axis, base_name, indent=0):
    scale_value = chain_length ** 0.5
    logging.info('{}scale_value: {}'.format(SPACE * indent, scale_value))

    controller_name = '{}_bend_and_stretch_anim'.format(base_name)
    logging.info(
        '{}controller_name: {}'.format(SPACE * indent, controller_name))

    controller = create.create_preset_curve(
        shape_preset='Arrow4',
        # transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_direction=chain_main_axis,
        scale=(scale_value,) * 3,
        name=controller_name)
    return controller


def _connect_chain_items(
        chain_items, chain_length, controller, null, base_name, indent=0):
    # Squash Set Range
    set_range = _create_squash_set_range(
        squash_leader_attr='.'.join((controller, 'tx')),
        chain_length=chain_length,
        base_name=base_name)
    logging.info('set_range: {}'.format(set_range))

    # Translate to Rotate Ratio Nodes
    ratio_nodes = _create_ratio_nodes(controller, null, base_name)

    for item in chain_items:
        logging.info('{}- {}'.format(SPACE, item))
        item_short = item.split('|')[-1]
        logging.info(
            '{}item_short: {}'.format(SPACE * (2 + indent), item_short))

        # Connect translates to rotate
        lead_settings = (('ty', 'rz', 1), ('tz', 'ry', -1), ('rx', 'rx', 1))
        for leader_channel, follower_channel, sign in lead_settings:
            ratio_mult = ratio_nodes.get(leader_channel)
            leader_attr = '.'.join((ratio_mult, 'output'))
            mult_name = '_'.join(
                [item_short, follower_channel, 'reverse', 'mult'])
            logging.info('mult_name: {}'.format(mult_name))
            if sign < 0:
                # Reverse leader_attr value if necessary
                reverse_mult = mc.createNode(
                    'multDoubleLinear', name=mult_name)
                logging.info('{}reverse_mult: {}'.format(
                    SPACE * (indent + 1), reverse_mult))
                mc.connectAttr(leader_attr, '.'.join([reverse_mult, 'input1']))
                mc.setAttr('.'.join([reverse_mult, 'input2']), sign)
                leader_attr = '.'.join([reverse_mult, 'output'])
            mc.connectAttr(leader_attr, '.'.join([item, follower_channel]))

        # Connections
        logging.info('set_range: {}'.format(set_range))
        source = '.'.join((set_range, 'outValueX'))
        dest = '.'.join((item, 'sx'))
        logging.info('Connecting {} --> {}...'.format(source, dest))
        mc.connectAttr(source, dest)


@maya_qt.undoable
def add_bend_and_stretch(
        chain_items, splits=5, base_name='', create_proxy=True):

    # Checks
    if not chain_items:
        raise RuntimeError('Please provide a joint chain')
    if splits and len(chain_items) != 2:
        raise RuntimeError(
            'splits argument can only be used when providing a base/tip joint '
            'chain. Only 2 joints are allowed.')
    if splits < 0:
        raise RuntimeError(
            'split must be a strictly positive integer (1, 2, 3, ...')

    # Get Base Name
    if not base_name:
        base_name = chain_items[0].split('|')[-1]
    logging.info('base_name: {}'.format(base_name))

    # Get Chain Length
    logging.info('Getting Chain Length...')
    chain_length = _get_chain_length(chain_items, indent=2)
    logging.info('{}chain_length: {}\n'.format(SPACE, chain_length))

    # Get Chain Main Axis
    logging.info('Getting Chain Primary Axis...')
    chain_main_axis = joints.get_main_axis(*chain_items)
    logging.info('{}chain_main_axis: {}\n'.format(SPACE, chain_main_axis))

    # Perform splits if required
    if splits and len(chain_items) == 2:
        logging.info('Splitting chain into {} splits...'.format(splits))
        chain_items = _add_splits(
            chain_items, splits, chain_length, base_name, indent=2)
        logging.info('chain_items: {}\n'.format(chain_items))

    # Create controller
    logging.info('Creating controller...')
    controller = _create_controller(
        chain_length, chain_main_axis, base_name, indent=2)
    logging.info('{}controller: {}\n'.format(SPACE, controller))

    # Create null
    logging.info("Creating controller's null...")
    null, controller = rig_tools.add_null(controller)
    matrix = mc.xform(chain_items[-1], q=True, ws=True, matrix=True)
    mc.xform(null, ws=True, matrix=matrix)

    # Connect chain items
    logging.info('Connecting chain_items...')
    _connect_chain_items(
        chain_items, chain_length, controller, null, base_name, indent=2)

    if create_proxy:
        logging.info('Creating Skin Proxy...')
        skin_proxy.create_skin_proxy(
            chain_items,
            pre_inter=0,
            post_inter=0,
            name=base_name,
            main_axis=chain_main_axis)
    mc.select(controller, r=True)
