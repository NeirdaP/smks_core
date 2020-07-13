import logging
import maya.cmds


SPACE = ' ' * 4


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
    selected_items = maya.cmds.ls(sl=True)

    if selected_items:
        maya.cmds.undoInfo(openChunk=True)
        slaves = selected_items[:-1]
        master = selected_items[-1]

        for slave in slaves:
            print "constraining slave {}".format(slave)
            if parentConstraint:
                maya.cmds.parentConstraint(master, slave, mo=maintainOffset)

            if pointConstraint:
                maya.cmds.pointConstraint(master, slave, mo=maintainOffset)

            if orientConstraint:
                maya.cmds.orientConstraint(master, slave, mo=maintainOffset)

            if scaleConstraint:
                maya.cmds.scaleConstraint(master, slave, mo=maintainOffset)
        maya.cmds.undoInfo(closeChunk=True)


def get_all_constraints():
    """."""
    constraints = []
    for c_type in ('parent', 'orient', 'point', 'aim'):
        constraint_type = '{}Constraint'.format(c_type)
        constraints.extend(maya.cmds.ls(type=constraint_type))
    return constraints


def select_all_constraints():
    """."""
    maya.cmds.select(get_all_constraints())


def get_maya_constraint(constraint_type):
    """
    For any given type, returns the maya function.

        - 'point': maya.cmds.pointConstraint
        - 'orient': maya.cmds.orientConstraint
        - 'parent': maya.cmds.parentConstraint
    """
    return maya.cmds.__dict__.get(constraint_type, None)


def create_constraint(
        leaders, follower, constraint_type, maintainOffset=False):
    """
    Create a constraint of the given constraint_type.

    from given leader item onto given follower item.
    """
    maya_constraint_func = get_maya_constraint(
        '{}Constraint'.format(constraint_type))
    logging.debug('maya_constraint_func: {}'.format(maya_constraint_func))
    logging.debug('leaders:')
    for leader in leaders:
        logging.debug('{}- {}'.format(SPACE, leader))

    logging.debug('follower: {}'.format(follower))
    locked_attrs = []
    # Un-Lock attrs
    for channel in 'trs':
        for axis in 'xyz':
            attr = '{}.{}{}'.format(follower, channel, axis)
            logging.debug('{}- {}'.format(SPACE * 2, attr))
            if maya.cmds.getAttr(attr, lock=True):
                logging.debug(
                    '{} is locked and will be temporarily unlocked'.format(
                        SPACE * 3))
                locked_attrs.append(attr)
                maya.cmds.setAttr(attr, lock=False)

    new_constraint_nodes = maya_constraint_func(
        leaders, follower, mo=maintainOffset)
    logging.debug('new_constraint_nodes: {}'.format(new_constraint_nodes))

    # Re-Lock attrs
    for attr in locked_attrs:
        logging.debug('{}Re-locking {}...'.format(SPACE, attr))
        maya.cmds.setAttr(attr, lock=True)
    return new_constraint_nodes[0]


def get_weight_alias_list(constraint):
    """Return alias list from a constraint node."""
    valid_types = ('parent', 'point', 'orient', 'scale')
    object_type = maya.cmds.objectType(constraint)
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

