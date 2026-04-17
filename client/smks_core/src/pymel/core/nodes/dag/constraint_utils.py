from __future__ import annotations

import pymel.core as pm
from pymel.core.nodetypes import (Transform, Joint, ParentConstraint,
                                  ScaleConstraint, AimConstraint)

from smks_core.src.maya.core.nodes.constraints.constants import WorldUpType
from smks_core.src.smks_utils.maths import Vector3


def aim_constraint(leader_node: str | Transform | Joint,
                   follower_node: str | Transform | Joint,
                   aim_vector: Vector3,
                   up_vector: Vector3,
                   world_up_type: WorldUpType,
                   world_up_object: str | Transform | Joint,
                   name: str,
                   maintain_offset: bool) -> AimConstraint:
    if world_up_type is None:
        world_up_type = WorldUpType.OBJECT

    return pm.aimConstraint(leader_node,
                            follower_node,
                            aimVector=aim_vector,
                            upVector=up_vector,
                            worldUpType=world_up_type,
                            worldUpObject=world_up_object,
                            name=name,
                            maintainOffset=maintain_offset)


def parent_constraint(leader_node: str | Transform | Joint,
                      follower_node: str | Transform | Joint,
                      name: str,
                      maintain_offset: bool) -> ParentConstraint:
    return pm.parentConstraint(leader_node,
                               follower_node,
                               name=name,
                               maintainOffset=maintain_offset)

def scale_constraint(leader_node: str | Transform | Joint,
                      follower_node: str | Transform | Joint,
                      name: str,
                      maintain_offset: bool) -> ScaleConstraint:
    return pm.scaleConstraint(leader_node,
                               follower_node,
                               name=name,
                               maintainOffset=maintain_offset)

def geometry_constraint(leader_node: str | Transform | Joint,
                        follower_node: str | Transform | Joint,
                        name: str):
    return pm.geometryConstraint(leader_node, follower_node, name=name)
