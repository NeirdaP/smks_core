from __future__ import annotations

# Maya
from maya.api import OpenMaya as om

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, Joint, AddDoubleLinear, BlendMatrix

from smks_core.src.pymel.core.built_shader import BuiltShader
from smks_core.src.pymel.core.nodes.shader_utils import create_shader
# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName


# Core - Maya
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dg.enums import ShaderType
from smks_core.src.maya.core.plugins import load_plugin
from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.core.nodes.dg.shader_utils import (
    assign_shader_to_items)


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


def assign_shader(meshes: list[str],
                  shader_type: ShaderType,
                  shader_name: str,
                  use_existing: bool=False,
                  dry: bool=False) -> BuiltShader:
    """
    Assign a lambert shader to given meshes.
    """
    result = create_shader(shader_type, shading_node=shader_name,
                           use_existing=use_existing, dry=dry)
    shading_node = result.shading_node
    shading_engine = result.shading_engine

    if not shading_node:
        raise RuntimeError(f'Expected shading_node, got : {shading_node}.')

    if not shading_engine:
        raise RuntimeError(f'Expected shading_engine, got : {shading_engine}.')

    if type(meshes) not in (tuple, list):
        meshes = [meshes]

    if not dry:
        assign_shader_to_items(meshes, f'{shading_node}')
        pm.sets(shading_engine, forceElement=meshes)

    return BuiltShader(shading_node=shading_node,
                       shading_engine=shading_engine)


def create_add_double_linear(
        core_name: str,
        side: SideName=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> AddDoubleLinear:
    """
    Create and return a new addDoubleLinear dg node
    Args:
        core_name: core name used with the naming convention.
        side: side used with the naming convention.
        naming_convention: naming convention used to compute the name.

    Returns:
        new addDoubleLinear node pymel instance
    """
    item_type = MayaDgType.ADD_DOUBLE_LINEAR
    name = naming_convention.compute_name(core_name=core_name, item_type=item_type,
                                          side=side)
    new_node = dg_node(item_type, name=name)
    return new_node


def add_target_to_blend_matrix_node(blend: BlendMatrix) -> int:
    """
    Add a new target entry to the blendMatrix node to allow connection.
    Achieves the same result as clicking on the 'Add New Item' button from
    the Maya Attribute Editor.
    Args:
        blend: BlendMatrix

    Returns:
        New added index
    """
    # Get the existing array indices to figure out what the next index is:
    existing_indices = blend.target.get(mi=True)
    if existing_indices:
        next_idx = max(existing_indices) + 1
    else:
        next_idx = 0

    # Read an attribute on the element to cause it to be created.
    blend.target[next_idx].targetMatrix.get()
    return next_idx
