from pymel import core as pm
from pymel.core.nodetypes import Transform, Constraint

from smks_core.src.maya.core.nodes.constraints.constants import (
    CONSTRAINT_TYPES)
from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType


def get_incoming_constraints(constrained_node,
                             constraint_type: ConstraintType=None) -> list:
    if constraint_type is None:
        constraint_type = 'constraint'
    else:
        constraint_type = f'{constraint_type}Constraint'

    incoming_constraints = set(pm.listConnections(constrained_node,
                                type=constraint_type, s=True, d=False))
    return list(incoming_constraints)


def get_incoming_constraint(constrained_node: Transform,
                            constraint_type: ConstraintType) -> Constraint:
    return get_incoming_constraints(constrained_node, constraint_type)[0]


def get_maya_constraint(constraint_type):
    """
    For any given type, returns the maya function.

        - 'point': cmds.pointConstraint
        - 'orient': cmds.orientConstraint
        - 'parent': cmds.parentConstraint
    """
    return pm.__dict__.get(constraint_type, None)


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
