# Pymel
import pymel.core as pm
from pymel.core.nodetypes import Joint, Transform, Mesh

# Core - Maya
from smks_core.src.maya.nodes.dg.enums import MayaDgType

# Local Relative Imports
from .utils import create_locator


def rig_liquid_surface(anim: Transform, joints: list[Joint], mesh: Mesh):
    """
    For glasses surface. Allow to rig joints placed around the perimeter of
    a liquid surface in a glass.
    Returns:
    """
    for jnt in joints:
        jnt_mtx = pm.xform(jnt, ws=True, q=True, m=True)
        src_loc = create_locator(f'{jnt}_src_loc', matrix=jnt_mtx,
                                 parent=anim)
        src_shape = src_loc.getShape()
        dest_loc = create_locator(f'{jnt}_dest_loc', matrix=jnt_mtx)
        cpom = pm.createNode(MayaDgType.CLOSEST_POINT_ON_MESH)
        mesh.worldMesh[0].connect(cpom.inMesh)
        src_shape.worldPosition[0].connect(cpom.inPosition)

        cpom.result.position.connect(dest_loc.translate)
        pm.parentConstraint(dest_loc, jnt, mo=True)
