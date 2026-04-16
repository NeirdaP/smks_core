from __future__ import annotations

from maya.api import OpenMaya as om
from pymel import core as pm
from pymel.core import PyNode

from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType, RigDgType
from smks_core.src.maya.core.plugins import load_plugin


def build_non_rig_dag_node(
        item_type: MayaDgType | MayaShapeType | RigDgType,
        name: str,
        parent=None):
    if item_type not in (MayaDgType.ARC_LENGTH_DIMENSION,
                         MayaShapeType.FOLLICLE):
        parent = None
    return pm.createNode(item_type.value, n=name, parent=parent)


def dg_node(node_type: MayaDgType, name: str) -> PyNode:
    """
    Create and
    Args:
        node_type:
        name:

    Returns:
        return a new Dependency Graph node
    """
    new_node = pm.createNode(node_type.value, name=name)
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
