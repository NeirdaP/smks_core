from maya import cmds

from smks_core.src.smks_utils.maths import Vector3

# Local Imports
from .constants import WorldUpType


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
