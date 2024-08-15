import pymel.core as pm

from smks_core.logging import LOGGER, SPACE

from smks_core.maya.attributes.add import add_attr

from smks_core.maya.decorators import undoable


from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.nodes.create.dag import create_controller
from smks_core.maya.nodes.xforms.joints.joints import get_main_axis

from smks_core.maya.rigging.mass_conservation import add_mass_conservation
from smks_core.maya.rigging.rig_tools import add_null
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset


def _get_chain_length(chain_items, indent=0):
    length = 0
    for i, item in enumerate(chain_items):
        if i:
            translate = pm.xform(item, q=True, r=True, t=True)
            LOGGER.info(f'{SPACE * (indent + 1)}translate: {translate}')
            length += translate[0]
    LOGGER.info(f'{SPACE * indent}length: {length}')
    return length


def _add_splits(chain_items, splits, chain_length, core_name, side,
                naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    # Get max dist from chain length
    if len(chain_items) != 2:
        raise IndexError(f'Expected a chain_items list of 2 elements, '
                         f'got {len(chain_items)}')
    LOGGER.info('splits: {}'.format(splits))
    segment_length = float(chain_length) / float(splits)
    LOGGER.info(f'{SPACE * indent}segment_length: {segment_length}')
    chain_root = chain_items[0]
    chain_end = chain_items[-1]
    if not chain_root:
        raise RuntimeError(f'Expected a chain_root, got {chain_root}')
    if not chain_end:
        raise RuntimeError(f'Expected a chain_end, got {chain_end}')
    split_joints = [chain_root, ]
    for split in range(splits):
        split_name = naming_convention.get_name(core_name=core_name,
                                                item_type='skin_joint',
                                                side=side,
                                                extra_part=str(split + 1))
        split_joint = pm.duplicate(chain_root, po=True, n=split_name)[0]
        # if split:
        #     split_joint = mc.parent(split_joint, split_joints[-1])[0]
        # else:
        #     split_joint = mc.parent(split_joint, chain_root)[0]
        split_joint.setParent(split_joints[-1] if split else chain_root)

        # mc.setAttr('.'.join([split_joint, 'tx']), segment_length)
        split_joint.tx.set(segment_length)
        split_joints.append(split_joint)
    chain_end.setParent(split_joints[-1])
    split_joints.append(chain_end)
    return split_joints


def _create_squash_set_range(squash_leader_attr, chain_length, core_name,
                             side, naming_convention=DEFAULT_NAMING_CONVENTION):
    set_range = pm.createNode(
        'setRange',
        # name='_'.join((base_name, 'squash', 'and', 'stretch', 'setRange'))
        name=naming_convention.get_name(
            core_name, 'setRange', side=side, extra_part='squash_and_stretch')
    )

    # Setting the range from - length (oldMinX) to + length (oldMaxX)
    # which makes a total of 2 lengths (maxX)
    #  Squash will be ineffective passed 2 length
    # settings = (
    #     ('oldMinX', -chain_length),
    #     ('oldMaxX', chain_length),
    #     ('minX', 0),
    #     ('maxX', 2),
    # )
    # for attr, value in settings:
    #     LOGGER.debug(
    #         'Setting {}.{} to value {}...'
    #         .format(set_range, attr, value))
    #     pm.setAttr('.'.join((set_range, attr)), value)

    set_range.oldMinX.set(-chain_length)
    set_range.oldMaxX.set(chain_length)
    set_range.minX.set(0)
    set_range.maxX.set(2)

    # connections = (
    #     (
    #         squash_leader_attr,
    #         '.'.join((set_range, 'valueX'))
    #     ),
    # )
    # for source, dest in connections:
    #     LOGGER.debug('Connecting {} --> {}...'.format(source, dest))
    #     pm.connectAttr(source, dest)

    pm.connectAttr(squash_leader_attr, set_range.valueX)
    return set_range


def _get_mult_name(channel, core_name, side,
                   naming_convention=DEFAULT_NAMING_CONVENTION):
    particle = 'bend_{}'.format(channel)
    if channel == 'x':
        particle = 'twist'
    # return '_'.join([base_name, particle, 'ratio', 'mult'])
    return naming_convention.get_name(
        core_name,
        'multDoubleLinear',
        side=side,
        extra_part='{}_{}'.format(particle, 'ratio')
    )


def _create_ratio_nodes(
        controller, null, core_name, side,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    ratio_nodes = {}
    bend_ratio_attr = add_attr(null, 'double', 'bendRatio', dv=1)
    twist_ratio_attr = add_attr(null, 'double', 'twistRatio', dv=1)
    for channel in 'xyz':
        ratio_mult = pm.createNode(
            'multDoubleLinear',
            name=_get_mult_name(channel, core_name, side, naming_convention))
        trans = 't{}'.format(channel)
        twist = 'r{}'.format(channel)
        if channel in 'yz':
            connections = ('.'.join((controller.name(), trans)),
                           bend_ratio_attr)
            ratio_nodes[trans] = ratio_mult
        else:
            connections = ('.'.join((controller.name(), twist)),
                           twist_ratio_attr)
            ratio_nodes[twist] = ratio_mult
        for i, source in enumerate(connections):
            dest = '{}.input{}'.format(ratio_mult, (i + 1))
            LOGGER.info('Connecting {} --> {}...'.format(source, dest))
            pm.connectAttr(source, dest)
    return ratio_nodes


def _create_controller(chain_length, chain_main_axis, core_name, side=None,
                       naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    scale_value = chain_length ** 0.5
    LOGGER.info('{}scale_value: {}'.format(SPACE * indent, scale_value))

    # controller_name = '{}_bend_and_stretch_anim'.format(base_name)
    # LOGGER.info(
    #     '{}controller_name: {}'.format(SPACE * indent, controller_name))

    # controller = create.preset_curve(
    #     shape_preset='Arrow4',
    #     # transform_type=DEFAULT_TRANSFORM_TYPE,
    #     shape_direction=chain_main_axis,
    #     scale=(scale_value,) * 3,
    #     name=controller_name)
    controller = create_controller(core_name=core_name,
                                   naming_convention=naming_convention,
                                   side=side, extra_part='bend_and_stretch',
                                   scale=(scale_value,) * 3,
                                   shape_direction=chain_main_axis,
                                   shape_preset=ShapePreset.ARROW4)
    return controller


def _connect_chain_items(
        chain_items, chain_length, controller, null, core_name, side,
        mass_compensation,
        naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    # Squash Set Range
    set_range = _create_squash_set_range(
        squash_leader_attr='.'.join((controller.nodeName(), 'tx')),
        chain_length=chain_length,
        core_name=core_name,
        side=side,
        naming_convention=naming_convention
    )
    LOGGER.info('set_range: {}'.format(set_range))

    # Translate to Rotate Ratio Nodes
    ratio_nodes = _create_ratio_nodes(
        controller, null, core_name, side, naming_convention)

    mass_comp_blend = None
    if mass_compensation:
        # base_name = naming_convention.get_name(core_name, side=side)
        mass_comp_output = add_mass_conservation(
            stretch_ratio_attr=set_range.outValueX,
            core_name=core_name,
            side=side,
            naming_convention=naming_convention
        )
        LOGGER.info('mass_comp_output: {}'.format(mass_comp_output))

        mass_comb_blend_attr = add_attr(
            controller, 'double', 'mass_conservation', dv=1, min_value=0,
            max_value=1)
        mass_comp_blend = pm.createNode(
            'blendColors', name=naming_convention.get_name(
                core_name, side=side, item_type='blendColors'))
        pm.connectAttr(mass_comb_blend_attr, mass_comp_blend.blender)
        pm.connectAttr(mass_comp_output, mass_comp_blend.color1R)
        mass_comp_blend.color2R.set(1)

    for item in chain_items:
        LOGGER.info('{}- {}'.format(SPACE, item))
        item_short = item.split('|')[-1]
        LOGGER.info(
            '{}item_short: {}'.format(SPACE * (2 + indent), item_short))

        # Connect translates to rotate
        lead_settings = (('ty', 'rz', 1), ('tz', 'ry', -1), ('rx', 'rx', 1))
        for leader_channel, follower_channel, sign in lead_settings:
            ratio_mult = ratio_nodes.get(leader_channel)
            leader_attr = ratio_mult.output
            # mult_name = '_'.join(
            #     [item_short, follower_channel, 'reverse', 'mult'])

            if sign < 0:
                # Reverse leader_attr value if necessary
                core_name = '_'.join([item_short, follower_channel])
                mult_name = naming_convention.get_name(core_name,
                                                       'multiplyDivide',
                                                       side=side,
                                                       extra_part='reverse')
                LOGGER.info('mult_name: {}'.format(mult_name))
                reverse_mult = pm.createNode(
                    'multDoubleLinear', name=mult_name)
                LOGGER.info('{}reverse_mult: {}'.format(
                    SPACE * (indent + 1), reverse_mult))
                pm.connectAttr(leader_attr, reverse_mult.input1)
                pm.setAttr(reverse_mult.input2, sign)
                leader_attr = reverse_mult.output
            pm.connectAttr(leader_attr, '{}.{}'.format(item.name(),
                                                       follower_channel))

        # Connections
        LOGGER.info('set_range: {}'.format(set_range))
        # source = '.'.join((set_range, 'outValueX'))
        # dest = '.'.join((item, 'sx'))
        # LOGGER.info('Connecting {} --> {}...'.format(source, dest))
        # pm.connectAttr(source, dest)
        LOGGER.info('Connecting {} --> {}...'.format(
            set_range.outValueX, item.sx))
        pm.connectAttr(set_range.outValueX, item.sx)
        if mass_comp_blend:
            pm.connectAttr(mass_comp_blend.output.outputR, item.sy)
            pm.connectAttr(mass_comp_blend.output.outputR, item.sz)


@undoable
def add_bend_and_stretch(chain_items, splits=5, base_name='', create_proxy=True,
                         mass_compensation=True,
                         naming_convention=DEFAULT_NAMING_CONVENTION):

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
        # base_name = chain_items[0].split('|')[-1]
        base_name = chain_items[0].nodeName()
    LOGGER.info('base_name: {}'.format(base_name))

    # Get Chain Length
    LOGGER.info('Getting Chain Length...')
    chain_length = _get_chain_length(chain_items, indent=2)
    LOGGER.info('{}chain_length: {}\n'.format(SPACE, chain_length))

    # Get Chain Main Axis
    LOGGER.info('Getting Chain Primary Axis...')
    chain_main_axis = get_main_axis(*chain_items)
    LOGGER.info('{}chain_main_axis: {}\n'.format(SPACE, chain_main_axis))

    core_name = naming_convention.get_core_name(base_name)
    side = naming_convention.get_side(base_name)

    # Perform splits if required
    if splits:
        LOGGER.info('Splitting chain into {} splits...'.format(splits))
        chain_items = _add_splits(chain_items, splits, chain_length, core_name,
                                  side, indent=2)
        LOGGER.info('chain_items: {}\n'.format(chain_items))

    # Create controller
    LOGGER.info('Creating controller...')
    controller = _create_controller(chain_length, chain_main_axis,
                                    core_name=core_name, side=side, indent=2)
    LOGGER.info('{}controller: {}\n'.format(SPACE, controller))

    # Create null
    LOGGER.info("Creating controller's null...")
    null = add_null(controller)
    matrix = pm.xform(chain_items[-1], q=True, ws=True, matrix=True)
    pm.xform(null, ws=True, matrix=matrix)

    # Connect chain items
    LOGGER.info('Connecting chain_items...')
    _connect_chain_items(
        chain_items, chain_length, controller, null, core_name, side,
        mass_compensation, naming_convention, indent=2)

    if create_proxy:
        LOGGER.info('Creating Skin Proxy...')
        from smks_core.pymonk.assets.maya import BUILDERS_MANAGER
        skin_proxy_builder = BUILDERS_MANAGER.get_builder('SkinProxyBuilder')
        skin_proxy_builder.create_skin_proxy(chain_items,
                                             pre_inter=0,
                                             post_inter=0,
                                             name=base_name,
                                             main_axis=chain_main_axis)
    pm.select(controller, r=True)
