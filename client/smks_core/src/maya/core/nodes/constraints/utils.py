from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3

# core - Maya

# Local Imports
from .constants import CONSTRAINT_TYPES
from .enums import WorldUpType


def aim_constrain_with_object_rotation(leader_transform, follower_transform,
                                       up_object):
    """
    Add an aimConstraint from leader_transform onto follower_transform.
    Args:
        leader_transform:
        follower_transform:
        up_object:

    Returns:

    """
    x = (1, 0, 0)
    y = (0, 1, 0)
    cmds.aimConstraint(leader_transform,
                       follower_transform,
                       aimVector=x,
                       upVector=y,
                       worldUpType="objectrotation",
                       worldUpVector=y,
                       worldUpObject=up_object)


def aim_constraint(leader_node: str,
                   follower_node: str,
                   aim_vector: Vector3,
                   up_vector: Vector3,
                   world_up_type: WorldUpType,
                   world_up_object: str,
                   name: str,
                   maintain_offset: bool) -> str:
    if world_up_type is None:
        world_up_type = WorldUpType.OBJECT

    return cmds.aimConstraint(leader_node,
                            follower_node,
                            aimVector=aim_vector,
                            upVector=up_vector,
                            worldUpType=world_up_type,
                            worldUpObject=world_up_object,
                            name=name,
                            maintainOffset=maintain_offset)


def parent_constraint(leader_node: str,
                      follower_node: str,
                      name: str,
                      maintain_offset: bool) -> str:
    return cmds.parentConstraint(leader_node,
                                 follower_node,
                                 name=name,
                                 maintainOffset=maintain_offset)


def point_constraint(leader_node: str,
                      follower_node: str,
                      name: str,
                      maintain_offset: bool) -> str:
    return cmds.pointConstraint(leader_node, follower_node, name=name,
                                maintainOffset=maintain_offset)

def scale_constraint(leader_node: str,
                      follower_node: str,
                      name: str,
                      maintain_offset: bool) -> str:
    return cmds.scaleConstraint(leader_node,
                                follower_node,
                                name=name,
                                maintainOffset=maintain_offset)


def geometry_constraint(leader_node: str,
                        follower_node: str,
                        name: str):
    return cmds.geometryConstraint(leader_node, follower_node, name=name)


def check_constraint_types(constraint_types):
    for constraint_type in constraint_types:
        if constraint_type not in CONSTRAINT_TYPES:
            raise TypeError(f"Expected constraint type '{CONSTRAINT_TYPES}', "
                            f"got '{constraint_type}'.")
    return True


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


def get_constraint_leaders(constraint):
    connections = cmds.listConnections('{}.target'.format(constraint))
    leaders = []
    for connection in connections:
        if connection != constraint and connection not in leaders:
            leaders.append(connection)
    LOGGER.info('leaders: {}'.format(leaders))
    return leaders


def get_constraints_leaders(constraints=None):
    if not constraints:
        constraints = cmds.ls(type='constraint', sl=True)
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


def get_all_constraints():
    """."""
    constraints = []
    for c_type in CONSTRAINT_TYPES:
        constraints.extend(cmds.ls(type='{}Constraint'.format(c_type)))
    return constraints
