from __future__ import annotations

# Maya
from maya.api import OpenMaya as om

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint

# Core - Maya
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.plugins import load_plugin



def dg_node(node_type: MayaDgType,
            name: str,
            parent: Transform | Joint | None=None) -> PyNode:
    """
    Create and
    Args:
        node_type:
        name:
        parent: mandatory for arcLengthDimension nodes. Set to None otherwise.

    Returns:
        return a new Dependency Graph node
    """
    if not isinstance(node_type, MayaDgType):
        raise TypeError(f"Expected item_type of type (MayaDgType, RigDgType), "
                        f"got: {node_type=}")

    if node_type is MayaDgType.ARC_LENGTH_DIMENSION:
        assert pm.objExists(parent), ("Please provide a parent for arc "
                                         "length dimension nodes.")
    else:
        parent = None

    new_node = pm.createNode(node_type.value, name=name, parent=parent)
    return new_node


def create_matrix_nodes(leader, follower, mo=True, suffix='mx_const'):
    """
    Set mo=True if you want to maintain offset default if True
    """
    load_plugin('matrixNodes')

    if type(leader) is not pm.nodetypes.Transform:
        leader = PyNode(leader)
    if type(follower) is not pm.nodetypes.Transform:
        follower = PyNode(follower)
    # master_wim = cmds.getAttr(leader + '.wim')

    basename = '_'.join([_f for _f in [follower.name(), leader.name(),
                                       suffix] if _f])
    mm = pm.createNode('multMatrix', n=f'{basename}_mm')

    if mo:
        # follower_m = cmds.getAttr(follower + '.wm')
        # rp = list(cmds.getAttr(follower + '.rp')[0])
        # rpt = list(cmds.getAttr(follower + '.rpt')[0])
        rp = list(follower.rp.get())
        rpt = list(follower.rpt.get())
        rp_ofs = [-p - t for p, t in zip(rp, rpt)]

        rp_mat = [1.0, 0.0, 0.0, 0.0,
                  0.0, 1.0, 0.0, 0.0,
                  0.0, 0.0, 1.0, 0.0] + rp + [1.0]
        rp_imat = [1.0, 0.0, 0.0, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.0, 0.0, 1.0, 0.0] + rp_ofs + [1.0]

        mat = list(om.MMatrix(rp_mat)
                   * om.MMatrix(follower.wm.get())
                   * om.MMatrix(leader.wim.get()))

        # Apply compound offset
        mm.i[0].set(mat)

        # Remove pivot offsets
        mm.i[3].set(rp_imat)

    # Connect leader world
    pm.connectAttr(leader.wm, mm.i[int(mo)], f=True)

    # Connect follower parent inverse
    pm.connectAttr(follower.pim, mm.i[int(mo) + 1], f=True)

    dm = pm.createNode(f'decomposeMatrix', n='{basename}_dm')

    # cmds.connectAttr(mm + '.o', dm + '.imat', f=1)
    pm.connectAttr(mm.o, dm.imat, f=True)
    return [mm, dm]
