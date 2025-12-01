from maya import cmds

from smks_core.src.maya.core.nodes.constraints.get.cmds import (
    get_constraints_leaders, get_all_constraints)


def select_constraint_leaders(constraints: list=None):
    if not constraints:
        constraints = cmds.ls(type='constraint', sl=True)
    cmds.select(get_constraints_leaders(constraints), r=True)


def mass_constraint(parentConstraint=True, pointConstraint=False,
                    orientConstraint=False, scaleConstraint=False,
                    maintainOffset=True):
    """
    Mass Constraint.

    Add constraints on every selected object, one by one, using last selected
    item as the master.
    """
    selected_items = cmds.ls(sl=True)

    if selected_items:
        cmds.undoInfo(openChunk=True)
        slaves = selected_items[:-1]
        master = selected_items[-1]

        for slave in slaves:
            print(("constraining slave {}".format(slave)))
            if parentConstraint:
                cmds.parentConstraint(master, slave, mo=maintainOffset)

            if pointConstraint:
                cmds.pointConstraint(master, slave, mo=maintainOffset)

            if orientConstraint:
                cmds.orientConstraint(master, slave, mo=maintainOffset)

            if scaleConstraint:
                cmds.scaleConstraint(master, slave, mo=maintainOffset)
        cmds.undoInfo(closeChunk=True)


def select_all_constraints():
    """."""
    cmds.select(get_all_constraints())


def remove_constraints(item):
    """Delete all item's constraints."""
    connections = cmds.listConnections(item, type='constraint', s=True, d=False)
    if connections:
        cmds.delete(list(set(connections)))


def update_up(pattern, new_up):
    """Update upObject with new_up on a pattern-based aimConstraints list."""
    constraints = cmds.ls(pattern, sn=True)
    for constraint in constraints:
        cmds.aimConstraint(constraint, e=True, worldUpObject=new_up)
