from pymel import core as pm

from smks_core.src.maya.nodes.constraints.constants import CONSTRAINT_TYPES
from smks_core.src.maya.nodes.constraints.get.pymel import (check_constraint_leaders,
                                                            get_maya_constraint)
from smks_core.src.maya.nodes.dg.dg_create import create_matrix_nodes
from smks_core.src.python.lists import as_list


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


def check_constraint_types(constraint_types):
    for constraint_type in constraint_types:
        if constraint_type not in CONSTRAINT_TYPES:
            raise TypeError(f"Expected constraint type '{CONSTRAINT_TYPES}', "
                            f"got '{constraint_type}'.")
    return True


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

        mm, dm = create_matrix_nodes(leader, follower, mo, suffix)

        for i, _ in enumerate(['t', 'r', 's', 'sh']):
            if chn[i] == 1:
                pm.connectAttr(f'{dm}.o{_}', f'{follower}.{_}', f=1)

        if '.JointOrient' in follower.listAttr():
            follower.jo.set([0, 0, 0])
        rv.append([mm, dm])

    return rv


def mass_constrain_items(leader_nulls, leader_items_dict, follower_items):
    for null, follower_item in zip(leader_nulls, follower_items):
        anim = leader_items_dict.get(null)
        leader_item = anim if anim else null
        pm.parentConstraint(leader_item, follower_item)
        pm.scaleConstraint(leader_item, follower_item)
