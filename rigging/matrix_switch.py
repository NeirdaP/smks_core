import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
from smks_core.utils.maya import attributes, decorators, xforms


def get_nice_names_from_exceptions(leader_items, exceptions):
    """
    Return nices names for each leader item from a given list of exceptions.
    """
    nice_names = []
    for leader_item in leader_items:
        LOGGER.debug('{}- {}'.format(SPACE, leader_item))
        name_parts = leader_item.split('_')
        for exception in exceptions:
            while exception in name_parts:
                LOGGER.debug(
                    '{}Removing exception {}...'.format(SPACE * 2, exception))
                name_parts.remove(exception)
        nice_name = ' '.join(name_parts)
        nice_names.append(nice_name)

    for leader_item, nice_name in zip(leader_items, nice_names):
        LOGGER.debug('{}- leader_item: {}'.format(SPACE, leader_item))
        LOGGER.debug('{}nice_name: {}'.format(SPACE * 2, nice_name))

    return nice_names


def get_nice_names(leader_items, ignore_namespace=True):
    """
    Return a list of nice names built from each of the given leader_items.
    """
    exceptions = ['anim', 'parent', 'null']
    side_exceptions = list(exceptions)
    side_exceptions.extend('lcr')
    nice_names = get_nice_names_from_exceptions(leader_items, side_exceptions)
    if len(set(nice_names)) < len(nice_names):
        nice_names = get_nice_names_from_exceptions(leader_items, exceptions)
    nice_names = [n.capitalize() for n in nice_names]
    if ignore_namespace:
        nice_names = [_.split(':')[-1] for _ in nice_names]
    return nice_names


def get_enum(leaders):
    nice_names = get_nice_names(leaders)
    LOGGER.debug('nice_names:')
    for name in nice_names:
        LOGGER.debug('{}- {}'.format(SPACE, name))

    en = ':'.join(nice_names)
    return en


def add_control_attr(controller, leaders, default_leader_index, prefix=''):
    LOGGER.debug('prefix: {}'.format(prefix))

    basename = '_'.join([_f for _f in [prefix, 'matrix'] if _f])

    smks_core.utils.maya.attributes.add.add_attr(
        controller, attr_type='separator', ln='{}_switch'.format(basename))

    control_attr = smks_core.utils.maya.attributes.add.add_attr(
        controller,
        attr_type='enum',
        ln='{}_leader'.format(basename),
        en=get_enum(leaders),
        dv=None)
    mc.setAttr(control_attr, default_leader_index)
    return control_attr


def get_attrs(t, r, s, sh):
    attrs = [
        attr for option, attr in zip([t, r, s, sh], ['t', 'r', 's', 'sh'])
        if option]
    LOGGER.debug('attrs:')
    for attr in attrs:
        LOGGER.debug('{}- {} ({})'.format(SPACE, attr, option))


def connect_control_attr(
        leader_items, follower, control_attr, decompose_matrix_nodes,
        t=True, r=True, s=True, sh=True, f=True, reset_joint_orient=True):

    follower_short = follower.split('|')[-1]
    LOGGER.debug('follower_short: {}'.format(follower_short))

    # Get attrs list
    attrs = get_attrs(t, r, s, sh)

    cnds = {}
    for i, leader_item in enumerate(leader_items):
        LOGGER.debug('{}leader_item ({}): {}'.format(SPACE, i, leader_item))
        decompose_matrix_node = decompose_matrix_nodes.get(leader_item)
        attr_dict = {}
        LOGGER.debug('{}attrs:'.format(SPACE * 2))
        for attr in attrs:
            LOGGER.debug('{}- {} ({})'.format(SPACE * 3, attr))
            # Create network --------------------------------------
            cnd = mc.createNode(
                'condition',
                name='{}_{}_{}_switch_cnd'.format(
                    follower_short, leader_item, attr))

            # Set Network nodes values ----------------------------
            mc.setAttr('{}.firstTerm'.format(cnd), i)
            mc.connectAttr(control_attr, '{}.secondTerm'.format(cnd))

            mc.connectAttr(
                '{}.o{}'.format(decompose_matrix_node, attr),
                '{}.colorIfTrue'.format(cnd))
            if i:
                previous_attr_dict = cnds.get(leader_items[i - 1])
                LOGGER.debug('{}previous_attr_dict: {}'.format(
                    SPACE * 4, previous_attr_dict))
                mc.connectAttr(
                    '{}.outColor'.format(previous_attr_dict.get(attr)),
                    '{}.colorIfFalse'.format(cnd))
            else:
                mc.setAttr('{}.colorIfFalse'.format(cnd), 0, 0, 0)

            attr_dict[attr] = cnd
        cnds[leader_item] = attr_dict

    for attr in attrs:
        last_cnd = cnds.get(leader_items[-1]).get(attr)
        mc.connectAttr(
            '{}.outColor'.format(last_cnd),
            '{}.{}'.format(follower, attr), f=f)
        if attr == 'r' and reset_joint_orient:
            LOGGER.debug('Resetting joint orient...')
            jo_attr = ('{}.jo'.format(follower))
            if mc.objExists(jo_attr):
                mc.setAttr(jo_attr, 0, 0, 0)


@decorators.undoable_break
def matrix_switch(
        leaders, follower, controller=None, default_leader_index=0,
        t=True, r=True, s=True, sh=True, use_prefix=True):
    if not leaders:
        raise RuntimeError('No leader provided')
    if not follower:
        raise RuntimeError('No follower provided')
    for leader in leaders:
        if not mc.objExists(leader):
            raise RuntimeError('leader {} does not exist'.format(leader))
    if not mc.objExists(follower):
        raise RuntimeError('follower {} does not exist'.format(follower))

    LOGGER.debug('{}leaders: {}'.format(SPACE, leaders))
    LOGGER.debug('{}follower: {}'.format(SPACE, follower))

    if not controller:
        controller = follower

    prefix = ''
    if use_prefix:
        prefix = follower
        LOGGER.debug('Using prefix: {}'.format(prefix))
    control_attr = add_control_attr(
        controller, leaders, default_leader_index, prefix=prefix)

    decompose_matrix_nodes = {}
    for leader in leaders:
        mult_matrix, decompose_matrix = xforms.create_matrix_nodes(
            leader, follower)
        decompose_matrix_nodes[leader] = decompose_matrix

    connect_control_attr(
        leaders, follower, control_attr, decompose_matrix_nodes,
        t=t, r=r, s=s, sh=sh)
