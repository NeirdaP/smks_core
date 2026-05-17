from __future__ import annotations

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Constraint, Joint

from smks_core.src.maya.core.nodes.constraint_utils import (
    matrix_constraint as matrix_constraint_cmds)

# Core - Maya
from smks_core.src.maya.core.nodes.constraints.constants import (
    CONSTRAINT_TYPES)
from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType
from smks_core.src.smks_utils.python import as_list


def matrix_constraint(leader: Transform | Joint,
                      followers: list[Transform | Joint],
                      chn: tuple[bool]=(1, 1, 1, 1),
                      mo: bool=True,
                      suffix: str | None=None):
    """
    Perform a MatrixConstraint applied by given leader, on each provided
    followers.
    Args:
        leader:
        followers:
        chn:
        mo:
        suffix: Optional. Defaults to 'mx_const'

    Returns:
        A list of node lists, one for each follower.
    """
    followers_str = [str(f) for f in as_list(followers)]
    node_lists = matrix_constraint_cmds(str(leader), followers_str, chn=chn,
                                        mo=mo, suffix=suffix)
    return [[PyNode(n) for n in lst] for lst in node_lists]


def mass_constrain_items(leader_nulls, leader_items_dict, follower_items):
    for null, follower_item in zip(leader_nulls, follower_items):
        anim = leader_items_dict.get(null)
        leader_item = anim if anim else null
        pm.parentConstraint(leader_item, follower_item)
        pm.scaleConstraint(leader_item, follower_item)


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


def constraint_snap(item_to_snap, target_item, delete_const=True):
    p_const = pm.parentConstraint(target_item, item_to_snap)
    if delete_const:
        pm.delete(p_const)
