from __future__ import annotations

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform, Constraint

# Core - Maya
from smks_core.src.maya.core.nodes.dag.transforms.utils import (
    reset_local_transform)

# Core -Utils
from smks_core.src.smks_utils.python import as_list

# Core - Maya
from smks_core.src.maya.core.nodes.constraints.constants import (
    CONSTRAINT_TYPES)
from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType

# Core - Pymel
from smks_core.src.pymel.core.nodes.dg.utils import create_matrix_nodes


def matrix_constraint(leader, followers, chn=(1, 1, 1, 1), mo=True,
                      suffix='mx_const'):
    """
    Perform a MatrixConstraint applied by given leader, on each provided
    followers.
    """
    if type(leader) is not pm.nodetypes.Transform:
        leader = pm.PyNode(leader)

    rv = []
    for follower in as_list(followers):
        if type(follower) is not pm.nodetypes.Transform:
            follower = pm.PyNode(follower)

        mm = create_matrix_nodes(leader, follower, mo, suffix)

        if chn == (1, 1, 1, 1):
            pm.connectAttr(mm.matrixSum, follower.offsetParentMatrix, f=True)
            reset_local_transform(follower.fullPathName())
            rv.append([mm])
        else:
            basename = f"{follower.nodeName()}_{leader.nodeName()}_{suffix}"
            pm_node = pm.createNode('pickMatrix', n=f'{basename}_pm')
            pm.connectAttr(mm.matrixSum, pm_node.inputMatrix, f=True)
            pm_node.useTranslate.set(chn[0])
            pm_node.useRotate.set(chn[1])
            pm_node.useScale.set(chn[2])
            pm_node.useShear.set(chn[3])
            pm.connectAttr(pm_node.outputMatrix, follower.offsetParentMatrix,
                           f=True)
            reset_local_transform(follower.fullPathName())
            rv.append([mm, pm_node])

    return rv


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
