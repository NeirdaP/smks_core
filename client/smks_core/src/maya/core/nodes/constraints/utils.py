from maya import cmds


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
