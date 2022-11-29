"""Module regrouping tools to create constraint_switches."""
from smks_core.logging import LOGGER, SPACE
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import attributes, constraint, decorators


LINE = '-' * 80


def get_nice_names_from_exceptions(leader_items, exceptions):
    """
    Return nices names for each leader item from a given list of exceptions.
    """
    nice_names = []
    for leader_item in leader_items:
        LOGGER.info('{}- {}'.format(SPACE, leader_item))
        name_parts = leader_item.split('_')
        for exception in exceptions:
            while exception in name_parts:
                LOGGER.info(
                    '{}Removing exception {}...'.format(SPACE * 2, exception))
                name_parts.remove(exception)
        nice_name = ' '.join(name_parts)
        nice_names.append(nice_name)

    for leader_item, nice_name in zip(leader_items, nice_names):
        LOGGER.info('{}- leader_item: {}'.format(SPACE, leader_item))
        LOGGER.info('{}nice_name: {}'.format(SPACE * 2, nice_name))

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


@decorators.undoable
def constraint_switch(
        constraint_types=[],
        leader_items=[],
        constrained_items=[],
        control_object='',
        default_leader_index=0,
        maintain_offset=True,
        ignore_namespaces=True,
        indent=0):
    """

    :param constraint_types: list of item among ('point', 'parent', 'orient',
    'scale')
    :type constraint_types: list, tuple
    :param leader_items: list of potential leader items
    :type leader_items: list
    :param constrained_items: list of elements to constrain
    :type constrained_items: list
    :param control_object: item that will hold the switch attribute
    :type control_object: Maya item
    :param default_leader_index:
    :type default_leader_index:
    :param maintain_offset:
    :type maintain_offset:
    :param ignore_namespaces:
    :type ignore_namespaces:
    :param indent:
    :type indent:
    :return:
    :rtype:
    """
    """Create a constraint switch system."""
    LOGGER.info('{}Applying constraint_switch...'.format(
        SPACE * (indent + 1)))
    world_parent_grp_name = 'world_parent_grp'
    leader_items = list(leader_items)
    # short_leader_items = [i.split('|')[-1] for i in leader_items]
    # if ignore_namespaces:
    #     LOGGER.info('ignoring namespaces...')
    #     short_leader_items = [i.split(':')[-1] for i in short_leader_items]
    # LOGGER.info('short_leader_items:')
    # for item in short_leader_items:
    #     LOGGER.info('{}- {}'.format(SPACE, item))

    # Check constraint_types ----------------------------------------------
    LOGGER.info('{}Checking constraint_types...'.format(SPACE * (indent + 2)))
    valid_constraint_types = ('point', 'parent', 'orient', 'scale')
    for constraint_type in constraint_types:
        if constraint_type not in valid_constraint_types:
            raise TypeError(
                "Expected constraint type '{}', got '{}'.".format(
                    valid_constraint_types, constraint_type))

    if not constrained_items:
        raise RuntimeError('Please provide at least one constrained_item')

    valid_types = (pm.nt.Transform, pm.nt.Joint)
    for item in constrained_items:
        item_type = type(item)
        if item_type not in valid_types:
            raise RuntimeError("item '{}' is of type ({}), expected {}".format(
                constrained_items, item_type, valid_types))

    LOGGER.info('{}constraint_types checked.'.format(SPACE * (indent + 2)))
    # ---------------------------------------------------------------------

    # Check leader_items --------------------------------------------------
    LOGGER.info('{}Checking leader_items...'.format(SPACE * (indent + 2)))
    unrecognized_leader_items = []
    LOGGER.info('{}leader_items:'.format(SPACE * (indent + 3)))
    for i, leader_item in enumerate(leader_items):
        # LOGGER.info('{}- {}'.format(SPACE * (indent + 4)), leader_item)
        LOGGER.info('{}- {}'.format(SPACE * (indent + 4), leader_item))
        if leader_item == 'World':
            LOGGER.info(
                "{}leader_item is 'World', looking for an existing "
                "world_parent_grp named '{}'".format(
                    SPACE * (indent + 5), world_parent_grp_name))
            if not pm.objExists(world_parent_grp_name):
                LOGGER.info(
                    "{}No world_parent_grp named '{}' could be found. "
                    "Creating one".format(
                        SPACE * (indent + 6), world_parent_grp_name))
                leader_items[i] = pm.createNode(
                    'transform', name=world_parent_grp_name)
                if pm.objExists('system_grp'):
                    pm.parent(world_parent_grp_name, 'system_grp')
                LOGGER.info(
                    "{}leader_items[{}]: '{}'".format(
                        SPACE * (indent + 7), i, leader_items[i]))
            else:
                leader_items[i] = pm.PyNode(world_parent_grp_name)
        else:
            if not pm.objExists(leader_item):
                LOGGER.info(
                    "{}leader_item {} doesn't exist".format(
                        SPACE * 2, leader_item))
                unrecognized_leader_items.append(leader_item)
    LOGGER.info('{}leader_items checked.'.format(SPACE * (indent + 2)))
    # ---------------------------------------------------------------------

    # ask user if parent must be created under the world or ignored when
    # parent could not be found
    force_creation = 0
    if unrecognized_leader_items:
        LOGGER.info('{}unrecognized_leader_items:'.format(
            SPACE * (indent + 2)))
        for item in unrecognized_leader_items:
            LOGGER.info('{}- {}'.format(SPACE, item))
        LOGGER.error(
            '{} leader items could not be found. Do you want to ignore '
            'them or to force the creation of a leader_null under the '
            'world for them anyway?'.format(
                len(unrecognized_leader_items)))
        # Choices: Ignore / Force Creation

        if force_creation:
            raise RuntimeError('forcing creation...Not Implemented Yet.')
        else:
            raise RuntimeError(
                'Constraint_switch aborted beacause of missing leader_items.')
    # ---------------------------------------------------------------------

    # Add Constraints -----------------------------------------------------
    LOGGER.info('{}\nAdding Constraints...'.format('-' * 80))
    # nice_constrained_items = get_nice_names(constrained_items)
    for constrained_item in constrained_items:
        LOGGER.info(
            '{}constrained_item: {}'.format(SPACE, constrained_item))
        # constrained_item_short = constrained_item.split('|')[-1]
        # LOGGER.info(
        #     '{}constrained_item_short: {}'.format(
        #         SPACE * 2, constrained_item_short))

        leader_nulls = []
        LOGGER.info('maintain_offset: {}'.format(maintain_offset))
        if maintain_offset:
            LOGGER.info('Activating maintain offset...')
            # for leader_item, short_leader_item in zip(
            #         leader_items, short_leader_items):
            for leader_item in leader_items:
                LOGGER.info('leader_item: {}'.format(leader_item))

                # Get Follower item matrix
                matrix = pm.xform(
                    constrained_item, query=True, ws=True, matrix=True)
                LOGGER.info('{}matrix: {}'.format(SPACE, matrix))

                # Create Leader Null
                if leader_item == 'World':
                    leader_item_short = leader_item.lower()
                else:
                    leader_item_short = leader_item.shortName()

                leader_null_name = ('_'.join([
                    constrained_item.shortName(),
                    leader_item_short,
                    'parent']))
                LOGGER.info(
                    '{}leader_null_name: {}'.format(
                        SPACE * 2, leader_null_name))
                leader_null = pm.createNode('transform', n=leader_null_name)
                LOGGER.info('leader_null: {}'.format(leader_null))

                # Apply matrix to leader_null
                pm.xform(leader_null, ws=True, matrix=matrix)

                # Parent leader_null to leader_item
                if pm.objExists(leader_item):
                    pm.parent(leader_null, leader_item)

                # Check new applied matrix
                # matrix = pm.xform(
                #     leader_null, query=True, ws=True, matrix=True)
                # LOGGER.info('{}matrix: {}'.format(SPACE, matrix))

                leader_nulls.append(leader_null)

            leader_items = list(leader_nulls)

        for constraint_type in constraint_types:
            # Create control attr on control object
            attributes.add_attr(
                control_object,
                attr_type='separator', ln='{}_switch'.format(
                    constraint_type))

            nice_names = get_nice_names(leader_items)
            LOGGER.info('nice_names:')
            for name in nice_names:
                LOGGER.info('{}- {}'.format(SPACE, name))

            en = ':'.join(nice_names)
            control_attr = attributes.add_attr(
                control_object,
                'enum', '_'.join((constraint_type, 'leader')),
                en=en, dv=default_leader_index)
            LOGGER.info(
                'default_leader_index: {}'.format(default_leader_index))
            LOGGER.info('len(nice_names): {}'.format(len(nice_names)))
            LOGGER.info('control_attr.get(): {}'.format(control_attr.get()))
            # pm.setAttr(control_attr, default_leader_index)
            # control_attr.set(default_leader_index)

            new_constraint = constraint.create_constraint(
                leader_items, constrained_item, constraint_type,
                maintainOffset=True)
            LOGGER.info("Added constraint: {}".format(new_constraint))

            weights_aliases = constraint.get_weight_alias_list(
                new_constraint)
            LOGGER.info("weights_aliases: {}".format(weights_aliases))

            for i, weight_alias in enumerate(weights_aliases):
                # Create network --------------------------------------
                cnd_node = pm.createNode(
                    'condition',
                    name='_'.join((
                        constrained_item.shortName(),
                        constraint_type,
                        leader_items[i].shortName(),
                        'switch',
                        'cnd')))

                # Set Network nodes values ----------------------------
                cnd_node.firstTerm.set(i)
                cnd_node.colorIfTrueR.set(1)
                cnd_node.colorIfFalseR.set(0)

                # Connect Network input and output --------------------
                pm.connectAttr(control_attr, cnd_node.secondTerm)
                pm.connectAttr(cnd_node.outColorR, weight_alias)

    LOGGER.info('Constraints Added.\n{}'.format('-' * 80))
    # ---------------------------------------------------------------------
