from __future__ import annotations

# Maya - DCC
from maya import cmds
from maya.api import OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_attributes)
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.plugins import load_plugin


def create_matrix_nodes(leader: str,
                        follower: str,
                        maintain_offset: bool=True,
                        suffix: str='mx_const') -> tuple[str, str]:
    """
    Builds a matrix-constraint network.
    Args:
        leader: leader transform node
        follower: follower transform node
        maintain_offset: True if you want to maintain offset. defaults to True.
        suffix: optional name suffix. Defaults to 'mx_const'.

    Returns:
        A tuple with a multMatrix and a decomposeMatrix nodes.
    """
    load_plugin('matrixNodes')

    basename = f"{follower}_{leader}_{suffix}"
    mm = cmds.createNode(MayaDgType.MULT_MATRIX.value, n=f'{basename}_mm')

    if maintain_offset:
        # follower_m = cmds.getAttr(follower + '.wm')
        # rp = list(cmds.getAttr(follower + '.rp')[0])
        # rpt = list(cmds.getAttr(follower + '.rpt')[0])
        rp = Vector3(cmds.getAttr(f"{follower}.rp"))
        rpt = Vector3(cmds.getAttr(f"{follower}.rpt"))
        # rp_ofs = [-p - t for p, t in zip(rp, rpt)]
        rp_ofs = -rp - rpt

        rp_mat = [1.0, 0.0, 0.0, 0.0,
                  0.0, 1.0, 0.0, 0.0,
                  0.0, 0.0, 1.0, 0.0] + list(rp) + [1.0]
        rp_imat = [1.0, 0.0, 0.0, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.0, 0.0, 1.0, 0.0] + list(rp_ofs) + [1.0]

        follower_world_matrix = cmds.getAttr(f"{follower}.wm")
        leader_world_inv_matrix = cmds.getAttr(f"{leader}.wim")

        mat = list(om.MMatrix(rp_mat)
                   * om.MMatrix(follower_world_matrix)
                   * om.MMatrix(leader_world_inv_matrix))

        # Apply compound offset
        cmds.setAttr(f"{mm}.i[0]", mat, type='matrix')

        # Remove pivot offsets
        cmds.setAttr(f"{mm}.i[3]", rp_imat, type='matrix')

    # Connect leader world
    connect_attributes(f"{leader}.wm", f"{mm}.i[{int(maintain_offset)}]",
                       force=True)

    # Connect follower parent inverse
    connect_attributes(f"{follower}.pim",
                       f"{mm}.i[{int(maintain_offset) + 1}]", force=True)

    dm = cmds.createNode(MayaDgType.DECOMPOSE_MATRIX.value, n=f'{basename}_dm')

    connect_attributes(f"{mm}.o", f"{dm}.imat", force=True)
    return mm, dm
