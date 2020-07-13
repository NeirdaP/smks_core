"""Module regrouping tools to create constraint_switches."""
import maya.cmds
import logging
import traceback
from smks_core.utils.maya import attributes, constraint
# reload(attributes)
# reload(constraint)


SPACE = ' ' * 4


def get_nice_names_from_exceptions(leader_items, exceptions):
    """Return nices names for each leader item from a given list of exceptions."""
    nice_names = []
    for leader_item in leader_items:
        logging.debug('{}- {}'.format(SPACE, leader_item))
        name_parts = leader_item.split('_')
        for exception in exceptions:
            while exception in name_parts:
                logging.debug(
                    '{}Removing exception {}...'.format(SPACE * 2, exception))
                name_parts.remove(exception)
        nice_name = ' '.join(name_parts)
        nice_names.append(nice_name)

    for leader_item, nice_name in zip(leader_items, nice_names):
        logging.debug('{}- leader_item: {}'.format(SPACE, leader_item))
        logging.debug('{}nice_name: {}'.format(SPACE * 2, nice_name))

    return nice_names


def get_nice_names(leader_items):
    """Return a list of nice names built from each of the given leader_items."""
    exceptions = ['anim', 'parent', 'null']
    side_exceptions = list(exceptions)
    side_exceptions.extend('lcr')
    nice_names = get_nice_names_from_exceptions(leader_items, side_exceptions)
    if len(set(nice_names)) < len(nice_names):
        nice_names = get_nice_names_from_exceptions(leader_items, exceptions)
    return [n.capitalize() for n in nice_names]


def constraint_switch(
        constraint_types=[],
        leader_items=[],
        constrained_items=[],
        control_object='',
        default_leader_index=0,
        maintain_offset=True,
        ignore_namespaces=True):
    """Create a constraint switch system."""
    maya.cmds.undoInfo(openChunk=True)
    leader_items = list(leader_items)
    short_leader_items = [i.split('|')[-1] for i in leader_items]
    if ignore_namespaces:
        short_leader_items = [i.split(':')[-1] for i in short_leader_items]
    logging.debug('short_leader_items:')
    for item in short_leader_items:
        logging.debug('{}- {}'.format(SPACE, item))
    try:
        # Check constraint_types ----------------------------------------------
        logging.debug('{}\nChecking constraint_types...'.format('-' * 80))
        valid_constraint_types = ('point', 'parent', 'orient', 'scale')
        for constraint_type in constraint_types:
            if constraint_type not in valid_constraint_types:
                logging.error(
                    "given constraint_type '{}' is not a valid constraint "
                    "type. Can olny be '{}'".format(
                        constraint_type, valid_constraint_types))
                return False

        if not constrained_items:
            logging.error('Please provide at least one constrained_item')
            return False
        valid_types = (str, unicode)
        for item in constrained_items:
            item_type = type(item)
            if item_type not in valid_types:
                logging.warning('item: {} is of type {}'.format(
                    constrained_items, item_type))
                raise RuntimeError(
                    "constrained_items must be of type: {}.".format(
                        valid_types))
        logging.debug('constraint_types checked.\n{}'.format('-' * 80))
        # ---------------------------------------------------------------------

        # Check leader_items --------------------------------------------------
        logging.debug('{}\nChecking eader_items...'.format('-' * 80))
        unrecognized_leader_items = []
        logging.debug('leader_items: ')
        for i, leader_item in enumerate(leader_items):
            logging.debug('{}- {}'.format(SPACE, leader_item))
            if leader_item == 'World':
                world_parent_grp = 'world_parent_grp'
                if not maya.cmds.objExists(world_parent_grp):
                    world_parent_grp = maya.cmds.createNode(
                        'transform', name=world_parent_grp)
                leader_items[i] = world_parent_grp
                logging.debug(
                    '{}renamed: {}'.format(SPACE * 2, leader_items[i]))
            else:
                if not maya.cmds.objExists(leader_item):
                    logging.debug(
                        "{}leader_item {} doesn't exist".format(
                            SPACE * 2, leader_item))
                    unrecognized_leader_items.append(leader_item)
        logging.debug('leader_items checked.\n{}'.format('-' * 80))
        # ---------------------------------------------------------------------

        # ask user if parent must be created under the world or ignored when
        # parent could not be found
        force_creation = 0
        if unrecognized_leader_items:
            logging.debug('unrecognized_leader_items:')
            for item in unrecognized_leader_items:
                logging.debug('{}- {}'.format(SPACE, item))
            logging.error(
                '{} leader items could not be found. Do you want to ignore '
                'them or to force the creation of a leader_null under the '
                'world for them anyway?'.format(
                    len(unrecognized_leader_items)))
            # Choices: Ignore / Force Creation

            if force_creation:
                logging.error('forcing creation...Not Implemented Yet.')
                return False
            else:
                return False
        # ---------------------------------------------------------------------

        # Add Constraints -----------------------------------------------------
        logging.debug('{}\nAdding Constraints...'.format('-' * 80))
        nice_constrained_items = get_nice_names(constrained_items)
        for constrained_item in constrained_items:
            logging.debug('{}constrained_item: {}'.format(SPACE, constrained_item))
            constrained_item_short = constrained_item.split('|')[-1]
            logging.debug(
                '{}constrained_item_short: {}'.format(
                    SPACE * 2, constrained_item_short))

            leader_nulls = []
            logging.debug('maintain_offset: {}'.format(maintain_offset))
            if maintain_offset:
                logging.debug('Activating maintain offset...')
                for leader_item, short_leader_item in zip(
                        leader_items, short_leader_items):
                    logging.debug('leader_item: {}'.format(leader_item))
                    logging.debug(
                        '{}short_leader_item: {}'.format(
                            SPACE, short_leader_item))

                    # Get Follower item matrix
                    matrix = maya.cmds.xform(
                        constrained_item, query=True, ws=True, matrix=True)
                    logging.debug('{}matrix: {}'.format(SPACE, matrix))

                    # Create Leader Null
                    leader_null_name = ('_'.join(
                        [constrained_item_short, short_leader_item, 'parent']))
                    logging.debug(
                        '{}leader_null_name: {}'.format(
                            SPACE * 2, leader_null_name))
                    leader_null = maya.cmds.createNode(
                        'transform', n=leader_null_name)
                    logging.debug('leader_null: {}'.format(leader_null))

                    # Apply matrix to leader_null
                    maya.cmds.xform(leader_null, ws=True, matrix=matrix)

                    # Parent leader_null to leader_item
                    leader_null = maya.cmds.parent(leader_null, leader_item)[0]

                    # Check new applied matrix
                    matrix = maya.cmds.xform(
                        leader_null, query=True, ws=True, matrix=True)
                    logging.debug('{}matrix: {}'.format(SPACE, matrix))

                    leader_nulls.append(leader_null)

                leader_items = list(leader_nulls)

            for constraint_type in constraint_types:
                # Create control attr on control object
                attributes.add_attr(
                    control_object,
                    attr_type='separator', ln='{}_switch'.format(
                        constraint_type))

                nice_names = get_nice_names(leader_items)

                en = ':'.join(nice_names)
                control_attr = attributes.add_attr(
                    control_object,
                    'enum', '_'.join((constraint_type, 'leader')),
                    en=en, dv=None)
                maya.cmds.setAttr(control_attr, default_leader_index)

                new_constraint = constraint.create_constraint(
                    leader_items, constrained_item, constraint_type)
                logging.debug("Added constraint: {}".format(new_constraint))

                weights_aliases = constraint.get_weight_alias_list(
                    new_constraint)
                logging.debug("weights_aliases: {}".format(weights_aliases))

                if weights_aliases:
                    i = 0
                    for weight_alias, leader_item in zip(
                            weights_aliases, leader_items):
                        # Create network --------------------------------------
                        cnd_node = maya.cmds.createNode(
                            'condition',
                            name='_'.join((
                                constrained_item_short,
                                constraint_type,
                                leader_item,
                                'switch',
                                'cnd')))

                        # Set Network nodes values ----------------------------
                        settings = (
                            ('.'.join((cnd_node, 'firstTerm')), i),
                            ('.'.join((cnd_node, 'colorIfTrueR')), 1),
                            ('.'.join((cnd_node, 'colorIfFalseR')), 0),
                        )
                        for setting in settings:
                            maya.cmds.setAttr(*setting)

                        # Connect Network input and output --------------------
                        connections = (
                            (control_attr, '.'.join((cnd_node, 'secondTerm'))),
                            (
                                '.'.join((cnd_node, 'outColorR')),
                                '.'.join((new_constraint, weight_alias))),
                        )
                        for connection in connections:
                            maya.cmds.connectAttr(*connection)

                        i += 1
        logging.debug('Constraints Added.\n{}'.format('-' * 80))
        # ---------------------------------------------------------------------
    except Exception:
        traceback.print_exc()
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return True
