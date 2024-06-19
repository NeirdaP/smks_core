import maya.cmds as mc
import pymel.core as pm
from pymel.core.nodetypes import Constraint, Transform

from smks_core.logging import LOGGER

from smks_core.maya.xforms import PM_TRANSFORM_TYPES


class ConstraintType:
    PARENT = 'parent'
    ORIENT = 'orient'
    POINT = 'point'
    AIM = 'aim'
    SCALE = 'scale'


CONSTRAINT_TYPES = (ConstraintType.PARENT,
                    ConstraintType.ORIENT,
                    ConstraintType.POINT,
                    ConstraintType.AIM,
                    ConstraintType.SCALE)


def get_constraint_leaders(constraint):
    connections = mc.listConnections('{}.target'.format(constraint))
    leaders = []
    for connection in connections:
        if connection != constraint and connection not in leaders:
            leaders.append(connection)
    LOGGER.info('leaders: {}'.format(leaders))
    return leaders


def get_constraints_leaders(constraints=None):
    if not constraints:
        constraints = mc.ls(type='constraint', sl=True)
    leaders = []
    for constraint in constraints:
        leaders += get_constraint_leaders(constraint)
    lead_amnt = len(leaders)
    const_amnt = len(constraints)
    lead_plural = 's' * (lead_amnt > 1)
    const_plural = 's' * (const_amnt > 1)
    LOGGER.info(f'returning {lead_amnt} leader{lead_plural}, '
                f'from {const_amnt} constraint{const_plural}.')
    return leaders

def get_incoming_constraints(constrained_node,
                            constraint_type: ConstraintType) -> list:
    incoming_constraints = set(pm.listConnections(constrained_node,
                                type=f'{constraint_type}Constraint',
                                s=True, d=False))
    return list(incoming_constraints)

def get_incoming_constraint(constrained_node: Transform,
                            constraint_type: ConstraintType) -> Constraint:
    return get_incoming_constraints(constrained_node, constraint_type)[0]


def select_constraint_leaders(constraints: list=None):
    if not constraints:
        constraints = mc.ls(type='constraint', sl=True)
    mc.select(get_constraints_leaders(constraints), r=True)


def mass_constraint(parentConstraint=True, pointConstraint=False,
                    orientConstraint=False, scaleConstraint=False,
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
            print(("constraining slave {}".format(slave)))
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
    for c_type in CONSTRAINT_TYPES:
        constraints.extend(mc.ls(type='{}Constraint'.format(c_type)))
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
    return pm.__dict__.get(constraint_type, None)


def check_constraint_leaders(leaders):
    """
    Check if the provided leaders are of the expected type.

    Parameters:
    - leaders (iterable): Iterable containing leader objects to be checked.

    Raises:
    - TypeError: If any leader is not of the expected type.

    Example:
    ```
    # Assuming leaders_list is a list of leader objects
    check_constraint_leaders(leaders_list)
    ```
    """
    for leader in leaders:
        if not isinstance(leader, PM_TRANSFORM_TYPES):
            raise TypeError(f'Expected leader of type {PM_TRANSFORM_TYPES}, '
                            f'got {type(leader)}')


def create_constraint(
        leaders, follower, constraint_type, maintain_offset=False):
    """
    Create a constraint of the given constraint_type.

    from given leader item onto given follower item.
    """
    check_constraint_leaders(leaders)
    maya_constraint_func = get_maya_constraint(f'{constraint_type}Constraint')

    locked_attrs = []
    # Un-Lock attrs
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.PyNode(f'{follower}.{channel}{axis}')
            if attr.get(lock=True):
                locked_attrs.append(attr)
                attr.set(lock=False)

    new_constraint_nodes = maya_constraint_func(leaders, follower,
                                                mo=maintain_offset)

    # Re-Lock attrs
    for attr in locked_attrs:
        attr.set(lock=True)
    return new_constraint_nodes


def get_weight_alias_list(constraint):
    """Return alias list from a constraint node."""
    constraint_type = constraint.type()
    if not constraint_type.endswith('Constraint'):
        raise TypeError(f'Given object is not a constraint and is of type '
                        f'{constraint_type}.')

    if constraint.type()[:-10] not in CONSTRAINT_TYPES:
        raise TypeError(f'Expected a constraint of type {CONSTRAINT_TYPES}, '
                        f'got: {constraint_type}.')

    maya_constraint_func = get_maya_constraint(constraint_type)
    return maya_constraint_func(constraint, query=True, weightAliasList=True)


def remove_constraints(item):
    """Delete all item's constraints."""
    connections = mc.listConnections(item, type='constraint', s=True, d=False)
    if connections:
        mc.delete(list(set(connections)))


def check_constraint_types(constraint_types):
    for constraint_type in constraint_types:
        if constraint_type not in CONSTRAINT_TYPES:
            raise TypeError(f"Expected constraint type '{CONSTRAINT_TYPES}', "
                            f"got '{constraint_type}'.")
    return True
