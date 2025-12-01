from maya import cmds
from smks_core.src.maya.core.nodes.xforms.cmds import (set_world_matrix,
                                                       get_world_matrix)


def create_plane(aim_axis, xform) -> str:
    plane_xform, node = cmds.polyPlane(axis=aim_axis, subdivisionsWidth=1,
                                       subdivisionsHeight=1,
                                       n=f'{xform}_rivet_geo')
    set_world_matrix(plane_xform, get_world_matrix(xform))
    return plane_xform
