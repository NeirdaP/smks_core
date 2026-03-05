import pymel.core as pm
from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3

from smks_core.src.maya.core.plugins import load_plugin


def unfold_uvs(system_msh, aim_vector: Vector3, abs_aim_axis_name: str):

    LOGGER.debug(f'self.abs_aim_axis_name: {abs_aim_axis_name}')
    pm.polyProjection(system_msh.faces, ch=False, type='Planar',
                      ibd=True, md=abs_aim_axis_name)
    pm.polyMapCut(system_msh.e[369], system_msh.e[371],
                  system_msh.e[373], system_msh.e[375],
                  system_msh.e[377], system_msh.e[379],
                  system_msh.e[381], system_msh.e[383],
                  system_msh.e[389], system_msh.e[391],
                  system_msh.e[393], system_msh.e[395],
                  system_msh.e[397], system_msh.e[399],
                  ch=True)
    pm.polyEditUV(system_msh.map[0:191], system_msh.map[352:364],
                  u=0, v=-1.0)

    # l: 192:351 front
    # l: 0:191 + 352:367 back

    # Unfold
    load_plugin('Unfold3D')
    shells = [[system_msh.map[192:351], ],
              [system_msh.map[0:191], system_msh.map[352:364]]]
    shell = shells[1] if sum(aim_vector) > 0 else shells[0]
    pm.polyFlipUV(shell, flipType=0, local=True, usePivot=True, pivotU=0.5,
                  pivotV=-0.5, cutUV=1)

    # raise RuntimeError('stop')
    for shell in shells:
        cmds.u3dOptimize(shell, iterations=8, power=1, surfangle=1,
                         borderintersection=False, triangleflip=True,
                         mapsize=1024, roomspace=0)

    pm.polyEditUV(shells[1], u=-0.738093, v=0.32150171)
    pm.polyNormalizeUV(system_msh.map[0:364], normalizeType=1,
                       preserveAspectRatio=True, centerOnTile=True,
                       normalizeDirection=0)