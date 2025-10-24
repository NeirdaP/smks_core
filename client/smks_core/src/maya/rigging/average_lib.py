import maya.cmds

from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.nodes.attributes.add import add_attr, add_separator
from smks_core.src.maya.nodes.attributes.copy import copy_attributes

from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.rigging.attribute_switches import (
    create_switch_attribute)


AXES = ('X', 'Y', 'Z')
COLORS = ('R', 'G', 'B')


# Private methods #########################################################
def _init_group(group_name):
    logger = LOGGER.getLogger("smks_core.rigging")
    if not maya.cmds.objExists(group_name):
        group = maya.cmds.group(em=True, n=group_name)
        return group
    else:
        groups_amount = maya.cmds.ls(group_name, sn=True)
        if len(groups_amount):
            if len(groups_amount) > 1:
                message = (
                    'More than one item is named {}'.format(group_name))
                logger.error(message)
                raise RuntimeError(message)
            elif len(groups_amount) == 1:
                return group_name


def _create_item_from_ref_item(system, ref_item, name_suffix,
                               item_type='joint'):

    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    logger.debug('')
    logger.debug('ref_item: {}'.format(ref_item))
    logger.debug('name_suffix: {}'.format(name_suffix))
    logger.debug('item_type: {}'.format(item_type))
    new_item_name = '_'.join((system.base_name, name_suffix))
    ref_item_type = maya.cmds.nodeType(ref_item)
    logger.debug('ref_item_type: {}'.format(ref_item_type))

    new_item = None
    create = 1
    if ref_item_type == item_type:
        new_item = maya.cmds.duplicate(
            ref_item, po=True, n=new_item_name)[0]
        create = 0
    else:
        logger.debug('item_type is not joint...')
        if ref_item_type not in ('transform', 'joint'):
            logger.debug(
                'ref_item_type is neither transform nor joint. '
                'Aborting.')
            return False
        if ref_item_type != 'joint':
            shapes = maya.cmds.listRelatives(ref_item, shapes=True)
            if not shapes:
                logger.debug(
                    'No shapes. Aborting.')
                return False

            shape_type = maya.cmds.objectType(shapes[0])
            logger.debug('shape_type: {}'.format(shape_type))
            if shape_type == item_type:
                logger.debug('shape_type is of queried item_type!')
                new_item = maya.cmds.duplicate(
                    ref_item, n=new_item_name)[0]
                relatives = maya.cmds.listRelatives(
                    ref_item, type='transform', fullPath=True)
                if relatives:
                    maya.cmds.delete(relatives)
                create = 0

    if create:
        # Create
        if item_type == 'joint':
            new_item = maya.cmds.joint(n=new_item_name)
        elif item_type == 'locator':
            new_item = maya.cmds.spaceLocator(n=new_item_name)[0]
        maya.cmds.parent(new_item, ref_item, relative=True)

    logger.debug('new_item: {}'.format(new_item))
    return new_item


def _create_rotate_master_axis_switch(master_item, input_item):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    inputs = ['{}.rotate{}'.format(input_item, i) for i in AXES]
    logger.debug('inputs: {}'.format(inputs))
    attr_name = 'master_rotation_axis'
    axis_switch_attrs = create_switch_attribute(master_item, attr_name, inputs,
                                                labels=AXES)
    return axis_switch_attrs


def _create_translate_master_axis_switch(master_item, input_item):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    inputs = ['{}.translate{}'.format(input_item, i) for i in AXES]
    logger.debug('inputs: {}'.format(inputs))
    attr_name = 'master_translate_axis'
    axis_switch_attrs = create_switch_attribute(master_item, attr_name, inputs,
                                                labels=AXES)
    return axis_switch_attrs


def _create_system_grp(system):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    system_grp_name = '_'.join((system.base_name, 'avg', 'system', 'grp'))
    system_grp = maya.cmds.group(em=True, n=system_grp_name)

    add_separator(system_grp, 'rotation_settings')
    rotation_factor_attrs = add_attr(system_grp, attr_type='double3',
                                     ln='rotation_factor',
                                     dv=(0.5, 0.5, 0.5), children=AXES)
    rotation_factor_attr = rotation_factor_attrs[0]

    rot_axis_switch_attrs = _create_rotate_master_axis_switch(system_grp,
                                                              system.main_item)
    master_axis_switch_attr, master_axis_switch_output_attr = (
        rot_axis_switch_attrs)

    add_attr(system_grp, attr_type='separator', ln='translation_settings')

    translate_axis_switch_attrs = _create_translate_master_axis_switch(
        system_grp, system.main_item)
    translate_switch_attr, translate_output_attr = translate_axis_switch_attrs

    _average_base_jnt(system, master_axis_switch_output_attr,
                      rotation_factor_attr)

    system.rot_master_axis_switch_attr = master_axis_switch_attr
    system.rot_master_axis_switch_output_attr = master_axis_switch_output_attr

    system.translate_master_axis_switch_attr = translate_switch_attr
    system.translate_master_axis_switch_output_attr = translate_output_attr

    logger.debug(f'system_grp: {system_grp}')
    return system_grp


def _create_avg_null(system, setup_grp):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    avg_null_name = '_'.join((system.base_name, 'avg', 'null'))
    avg_null = maya.cmds.group(em=True, n=avg_null_name)
    maya.cmds.parent(avg_null, system.main_item, relative=True)
    maya.cmds.parent(avg_null, world=True)
    maya.cmds.parent(avg_null, setup_grp)
    logger.debug('avg_null: {}'.format(avg_null))

    return avg_null


def _average_base_jnt(system, rotation_factor_attr):
    """
        multiply system.main_item rotation by input rotation_factor_attr
    and then feed it into system.base_jnt's rotation
    Args:
        system:
        rotation_factor_attr:

    Returns:

    """
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    # Create Multiply Divide
    avg_md_name = '_'.join((system.base_name, 'avg', 'md'))
    avg_md = maya.cmds.createNode('multiplyDivide', n=avg_md_name)
    logger.debug('md: {}'.format(avg_md))

    # Connect avg_md's output to base_jnt's rotation
    # Connect Attr
    new_connections = [(f'{system.main_item}.rotate', f'{avg_md}.input1'),
                       (rotation_factor_attr, f'{avg_md}.input2'),
                       (f'{avg_md}.output', f'{system.base_jnt}.rotate')]
    for master_attr, slave_attr in new_connections:
        maya.cmds.connectAttr(master_attr, slave_attr)


def _duplicate_am_attrs(source_item, destination_item):
    copy_attributes(source_item, destination_item, copy_value=True)
    return True


def _create_rotation_limit_lines(system, avg_null, as_joints=False):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    limit_lines = []
    line_length = 3.0
    settings = (('default', 'light blue'), ('min', 'green'), ('max', 'red'))
    for name, color in settings:
        line_name = '_'.join((system.base_name, name, 'rotation_line'))
        crv = maya.cmds.curve(d=1, p=[(0, 0, 0), (line_length, 0, 0)], k=[0, 1],
                              n=line_name)
        line = str(crv)
        logger.info(f'crv: {crv}')
        if as_joints:
            logger.info(f'crv: {crv}')
            # parent = maya.cmds.listRelatives(crv, parent=True)[0]
            new_crv_name = '_'.join((crv, 'crv'))
            logger.info(f'Renaming crv: {crv} into new_crv_name '
                        f'{new_crv_name}...')
            new_crv = maya.cmds.rename(crv, new_crv_name)
            logger.info(f'new_crv: {new_crv}')
            maya.cmds.select(cl=True)
            jnt = maya.cmds.joint(n=line_name)
            logger.info(f"Parenting crv '{crv}' to new_crv '{new_crv_name}'...")
            maya.cmds.parent(jnt, new_crv, r=True)
            maya.cmds.parent(jnt, world=True)
            # attributes.add_attr(
            #     jnt, attr_type='double', ln='animRadius', dv=1)
            # attributes.add_attr(
            #     jnt, attr_type='string', ln='amSide',
            #     dv=system.base_name.split('_')[0])

            shapes = maya.cmds.listRelatives(new_crv, shapes=True)
            for shape in shapes:
                maya.cmds.parent(shape, jnt, s=True, r=True)
            line = str(jnt)
            logger.info('Deleting new_crv: {}...'.format(new_crv))
            if not maya.cmds.objExists(new_crv):
                raise RuntimeError(
                    'new_crv {} does not exist'.format(new_crv))
            maya.cmds.delete(new_crv)

        logger.info(f'line: {line}')
        logger.info(f'color: {color}')
        set_color(line, color)
        maya.cmds.parent(line, avg_null, r=True)
        limit_lines.append(line)

    if limit_lines:
        logger.info('limit_lines:')
        for limit_line in limit_lines:
            logger.info('    - {}'.format(limit_line))

    return limit_lines
