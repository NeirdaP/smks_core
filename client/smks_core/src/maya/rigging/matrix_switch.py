import maya.cmds as mc

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable_break

from smks_core.src.maya.nodes.attributes.add import add_attr, add_separator
from smks_core.src.maya.nodes.dg.dg_create import create_matrix_nodes


# from smks_core.src.maya import undoable_break
#
# from smks_core.src.maya import create_matrix_nodes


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

    add_separator(controller, f'{basename}_switch')

    control_attr = add_attr(controller, attr_type='enum',
                            ln=f'{basename}_leader', en=get_enum(leaders),
                            dv=None)
    mc.setAttr(control_attr, default_leader_index)
    return control_attr


def get_attrs(t, r, s, sh):
    attrs = [attr for option, attr in zip([t, r, s, sh], ['t', 'r', 's', 'sh'])
             if option]
    LOGGER.debug('attrs:')
    for attr in attrs:
        LOGGER.debug(f'{SPACE}- {attr}')
    return attrs


def connect_control_attr(leader_items, follower, control_attr,
                         decompose_matrix_nodes, t=True, r=True, s=True,
                         sh=True, f=True, reset_joint_orient=True):

    follower_short = follower.split('|')[-1]
    LOGGER.debug(f'follower_short: {follower_short}')

    # Get attrs list
    attrs = get_attrs(t, r, s, sh)

    cnds = {}
    for i, leader_item in enumerate(leader_items):
        LOGGER.debug(f'{SPACE}leader_item ({i}): {leader_item}')
        decompose_matrix_node = decompose_matrix_nodes.get(leader_item)
        attr_dict = {}
        LOGGER.debug('{}attrs:'.format(SPACE * 2))
        for attr in attrs:
            LOGGER.debug(f'{SPACE * 3}- {attr}')
            # Create network --------------------------------------
            cnd = mc.createNode(
                'condition',
                name=f'{follower_short}_{leader_item}_{attr}_switch_cnd')

            # Set Network nodes values ----------------------------
            mc.setAttr(f'{cnd}.firstTerm', i)
            mc.connectAttr(control_attr, f'{cnd}.secondTerm')

            mc.connectAttr(f'{decompose_matrix_node}.o{attr}',
                           f'{cnd}.colorIfTrue')
            if i:
                previous_attr_dict = cnds.get(leader_items[i - 1])
                LOGGER.debug(f'{SPACE * 4}previous_attr_dict: '
                             f'{previous_attr_dict}')
                mc.connectAttr(f'{previous_attr_dict.get(attr)}.outColor',
                               f'{cnd}.colorIfFalse')
            else:
                mc.setAttr(f'{cnd}.colorIfFalse', 0, 0, 0)

            attr_dict[attr] = cnd
        cnds[leader_item] = attr_dict

    for attr in attrs:
        last_cnd = cnds.get(leader_items[-1]).get(attr)
        mc.connectAttr(f'{last_cnd}.outColor', f'{follower}.{attr}', f=f)
        if attr == 'r' and reset_joint_orient:
            LOGGER.debug('Resetting joint orient...')
            jo_attr = f'{follower}.jo'
            if mc.objExists(jo_attr):
                mc.setAttr(jo_attr, 0, 0, 0)


@undoable_break
def matrix_switch(leaders, follower, controller=None, default_leader_index=0,
                  t=True, r=True, s=True, sh=True, use_prefix=True):
    if not leaders:
        raise RuntimeError('No leader provided')
    if not follower:
        raise RuntimeError('No follower provided')
    for leader in leaders:
        if not mc.objExists(leader):
            raise RuntimeError(f'leader {leader} does not exist')
    if not mc.objExists(follower):
        raise RuntimeError(f'follower {follower} does not exist')

    LOGGER.debug(f'{SPACE}leaders: {leaders}')
    LOGGER.debug(f'{SPACE}follower: {follower}')

    if not controller:
        controller = follower

    prefix = ''
    if use_prefix:
        prefix = follower
        LOGGER.debug(f'Using prefix: {prefix}')
    control_attr = add_control_attr(controller, leaders, default_leader_index,
                                    prefix=prefix)

    decompose_matrix_nodes = {}
    for leader in leaders:
        mult_matrix, decompose_matrix = create_matrix_nodes(leader, follower)
        decompose_matrix_nodes[leader] = decompose_matrix

    connect_control_attr(leaders, follower, control_attr,
                         decompose_matrix_nodes, t=t, r=r, s=s, sh=sh)
