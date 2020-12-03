import logging
import maya.cmds as mc
import pymel.core as pm

SPACE = ' ' * 4


def get_constraint_leaders(constraint):
    connections = mc.listConnections('{}.target'.format(constraint))
    leaders = []
    for connection in connections:
        if connection != constraint and connection not in leaders:
            leaders.append(connection)
    logging.info('leaders: {}'.format(leaders))
    return leaders


def get_constraints_leaders(constraints=[]):
    if not constraints:
        constraints = mc.ls(type='constraint', sl=True)
    leaders = []
    for constraint in constraints:
        leaders += get_constraint_leaders(constraint)
    lead_amnt = len(leaders)
    const_amnt = len(constraints)
    logging.info('returning {} leader{} from {} constraint{}'.format(
        lead_amnt, 's' * lead_amnt > 1, const_amnt, 's' * const_amnt > 1))
    return leaders


def select_constraint_leaders(constraints=[]):
    if not constraints:
        constraints = mc.ls(type='constraint', sl=True)
    mc.select(get_constraints_leaders(constraints), r=True)


def mass_constraint(
        parentConstraint=True,
        pointConstraint=False,
        orientConstraint=False,
        scaleConstraint=False,
        maintainOffset=True):
    """
    Mass Constraint.

    Add constraints on every selected object, one by one, using last selected
    item as the master.
    """
    selected_items = mc.ls(sl=True)

    if selected_items:
        mc.undoInfo(openChunk=True)
        slaves = selected_items[:-1]
        master = selected_items[-1]

        for slave in slaves:
            print "constraining slave {}".format(slave)
            if parentConstraint:
                mc.parentConstraint(master, slave, mo=maintainOffset)

            if pointConstraint:
                mc.pointConstraint(master, slave, mo=maintainOffset)

            if orientConstraint:
                mc.orientConstraint(master, slave, mo=maintainOffset)

            if scaleConstraint:
                mc.scaleConstraint(master, slave, mo=maintainOffset)
        mc.undoInfo(closeChunk=True)


def get_all_constraints():
    """."""
    constraints = []
    for c_type in ('parent', 'orient', 'point', 'aim'):
        constraint_type = '{}Constraint'.format(c_type)
        constraints.extend(mc.ls(type=constraint_type))
    return constraints


def select_all_constraints():
    """."""
    mc.select(get_all_constraints())


def get_maya_constraint(constraint_type):
    """
    For any given type, returns the maya function.

        - 'point': mc.pointConstraint
        - 'orient': mc.orientConstraint
        - 'parent': mc.parentConstraint
    """
    return mc.__dict__.get(constraint_type, None)


def create_constraint(
        leaders, follower, constraint_type, maintainOffset=False):
    """
    Create a constraint of the given constraint_type.

    from given leader item onto given follower item.
    """
    for leader in leaders:
        if type(leader) is not pm.nt.Transform:
            raise TypeError(
                'leader {} should be of type {}. Got type {}.'.format(
                    leader, pm.nt.Transform, type(leader)))
    maya_constraint_func = get_maya_constraint(
        '{}Constraint'.format(constraint_type))
    logging.debug('maya_constraint_func: {}'.format(maya_constraint_func))
    logging.info('leaders:')
    for leader in leaders:
        logging.info('{}- {} ({})'.format(SPACE, leader, leader.type()))

    logging.info('follower: {} ({})'.format(follower, follower.type()))
    locked_attrs = []
    # Un-Lock attrs
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.Attribute(follower + '.' + channel + axis)
            logging.debug('{}- {}'.format(SPACE * 2, attr))
            if attr.get(lock=True):
                logging.debug(
                    '{} is locked and will be temporarily unlocked'.format(
                        SPACE * 3))
                locked_attrs.append(attr)
                attr.set(lock=False)

    new_constraint_nodes = maya_constraint_func(
        leaders, follower, mo=maintainOffset)
    logging.debug('new_constraint_nodes: {}'.format(new_constraint_nodes))

    # Re-Lock attrs
    for attr in locked_attrs:
        logging.debug('{}Re-locking {}...'.format(SPACE, attr))
        attr.set(lock=True)
    return new_constraint_nodes[0]


def get_weight_alias_list(constraint):
    """Return alias list from a constraint node."""
    valid_types = ('parent', 'point', 'orient', 'scale')
    object_type = mc.objectType(constraint)
    if 'Constraint' not in object_type:
        logging.error(
            "Given object is not a constraint and is of type '{}'".format(
                object_type))
        return False

    if object_type[:-10] not in valid_types:
        logging.error(
            "given object is not of a valid constraint_type ({}). Valid types"
            " are {}".format(object_type, valid_types))
        return False

    maya_constraint_func = get_maya_constraint(object_type)
    return maya_constraint_func(constraint, query=True, weightAliasList=True)


def remove_constraints(item):
    """Delete all item's contraints."""
    connections = mc.listConnections(item, type='constraint', s=True, d=False)
    if connections:
        mc.delete(list(set(connections)))
