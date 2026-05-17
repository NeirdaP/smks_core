from __future__ import annotations

# Maya - DCC
from maya import cmds
from maya.api import OpenMaya as om

from smks_core.src.maya.core.nodes.dag.hierarchy import get_parent
# Core - Utils
from smks_core.src.smks_utils.maths import Vector3

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_attributes)
from smks_core.src.maya.core.nodes.attributes.utils import get_attribute_value
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.naming.utils import get_short_name
from smks_core.src.maya.core.plugins import load_plugin


def create_matrix_nodes(leader: str,
                        follower: str,
                        maintain_offset: bool=True,
                        suffix: str='mx_const') -> str:
    """
    Builds a multMatrix node wired for a matrix constraint.
    The caller is responsible for connecting the output (.matrixSum) to the
    desired destination (offsetParentMatrix or a decomposeMatrix).
    """
    load_plugin('matrixNodes')

    leader_sn = get_short_name(leader)
    follower_sn = get_short_name(follower)

    basename = f"{follower_sn}_{leader_sn}_{suffix}"
    mm = cmds.createNode(MayaDgType.MULT_MATRIX.value, n=f'{basename}_mm')

    if maintain_offset:
        rp = Vector3(*get_attribute_value(f"{follower}.rp"))

        rpt = Vector3(*get_attribute_value(f"{follower}.rpt"))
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
    parent = get_parent(follower)
    connect_attributes(f"{parent}.im",
                       f"{mm}.i[{int(maintain_offset) + 1}]", force=True)

    return mm
