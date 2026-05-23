# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.python import as_list

# Local Imports
from .attributes import set_attribute
from .attributes.connection_utils import connect_attributes
from .dag.transforms.enums import MayaXform
from .dag.transforms.joint_utils import reset_joint_orient
from .dag.transforms.utils import reset_local_transform
from .dg import MayaDgType
from .dg.matrix_nodes import create_matrix_nodes


def matrix_constraint(leader: str,
                      followers: str | list[str],
                      chn: tuple[bool] | None=None,
                      mo: bool=True,
                      suffix: str | None=None):
    """
    Perform a MatrixConstraint applied by given leader, on each provided
    followers.
    Args:
        leader:
        followers:
        chn: defaults to (True, True, True, True)
        mo:
        suffix:

    Returns:

    """
    if suffix is None:
        suffix = 'mx_const'
    if chn is None:
        chn = (True, True, True, True)


    if not cmds.objectType(leader) in (MayaXform.TRANSFORM.value,
                                       MayaXform.JOINT.value):
        raise TypeError(f"Expected transform or joint, got: {leader=} of "
                        f"type: {type(leader)}")

    rv = []
    for follower in as_list(followers):
        if not cmds.objectType(follower) in (
            MayaXform.TRANSFORM.value, MayaXform.JOINT.value):
            raise TypeError(f"Expected transform or joint, got: {follower=} "
                            f"of type: {type(follower)}")

        mm = create_matrix_nodes(leader, follower, mo, suffix)

        if chn == (True, True, True, True):
            connect_attributes(f'{mm}.matrixSum',
                               f'{follower}.offsetParentMatrix',
                               force=True)
            reset_local_transform(follower)
            rv.append([mm])
        else:
            # Naming
            follower_sn = follower.split('|')[-1]
            leader_sn = leader.split('|')[-1]
            basename = f"{follower_sn}_{leader_sn}_{suffix}"

            # Building
            pm_node = cmds.createNode(MayaDgType.PICK_MATRIX.value,
                                      n=f'{basename}_pm')

            # Connections
            connect_attributes(f'{mm}.matrixSum', f'{pm_node}.inputMatrix',
                               force=True)
            set_attribute(pm_node, "useTranslate", chn[0])
            set_attribute(pm_node, "useRotate", chn[1])
            set_attribute(pm_node, "useScale", chn[2])
            set_attribute(pm_node, "useShear", chn[3])
            connect_attributes(f'{pm_node}.outputMatrix',
                               f'{follower}.offsetParentMatrix', force=True)
            reset_local_transform(follower)
            rv.append([mm, pm_node])

    return rv


def drive_local_matrix(leader: str, follower: str):
    connect_attributes(f"{leader}.dagLocalMatrix",
                       f"{follower}.offsetParentMatrix")
    reset_local_transform(follower)

def drive_world_matrix(leader: str, follower: str):
    connect_attributes(f"{leader}.worldMatrix",
                       f"{follower}.offsetParentMatrix")
    reset_local_transform(follower)
    reset_joint_orient(follower)
