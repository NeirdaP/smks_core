# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE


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
            cnd = cmds.createNode(
                'condition',
                name=f'{follower_short}_{leader_item}_{attr}_switch_cnd')

            # Set Network nodes values ----------------------------
            cmds.setAttr(f'{cnd}.firstTerm', i)
            cmds.connectAttr(control_attr, f'{cnd}.secondTerm')

            cmds.connectAttr(f'{decompose_matrix_node}.o{attr}',
                           f'{cnd}.colorIfTrue')
            if i:
                previous_attr_dict = cnds.get(leader_items[i - 1])
                LOGGER.debug(f'{SPACE * 4}previous_attr_dict: '
                             f'{previous_attr_dict}')
                cmds.connectAttr(f'{previous_attr_dict.get(attr)}.outColor',
                               f'{cnd}.colorIfFalse')
            else:
                cmds.setAttr(f'{cnd}.colorIfFalse', 0, 0, 0)

            attr_dict[attr] = cnd
        cnds[leader_item] = attr_dict

    for attr in attrs:
        last_cnd = cnds.get(leader_items[-1]).get(attr)
        cmds.connectAttr(f'{last_cnd}.outColor', f'{follower}.{attr}', f=f)
        if attr == 'r' and reset_joint_orient:
            LOGGER.debug('Resetting joint orient...')
            jo_attr = f'{follower}.jo'
            if cmds.objExists(jo_attr):
                cmds.setAttr(jo_attr, 0, 0, 0)
