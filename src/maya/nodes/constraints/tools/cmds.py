from maya import cmds as mc

from smks_core.src.maya.nodes.constraints.get.cmds import (get_constraints_leaders,
                                                           get_all_constraints)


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


def select_all_constraints():
    """."""
    mc.select(get_all_constraints())


def remove_constraints(item):
    """Delete all item's constraints."""
    connections = mc.listConnections(item, type='constraint', s=True, d=False)
    if connections:
        mc.delete(list(set(connections)))
