from typing import List

from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  set_world_matrix)
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.python.maths.vectors.data_formats import Vector3D
from smks_core.src.python.object_types import check_types


def create_plane(aim_axis, xform):
    plane_xform, node = cmds.polyPlane(axis=aim_axis, subdivisionsWidth=1,
                                       subdivisionsHeight=1,
                                       n=f'{xform}_rivet_geo')
    set_world_matrix(plane_xform, get_world_matrix(xform))
    return plane_xform

@undoable
def parent_to_rivet_on_plane(aim_axis: Vector3D, xforms: List[str]):
    check_types(xforms, str, 'xforms')
    LOGGER.info(f'plane_normal: {aim_axis}')
    rivet_and_plane_dict = {}
    for xform in xforms:
        plane_xform = create_plane(aim_axis, xform)
        edges = cmds.ls(f'{plane_xform}.e[0]', f'{plane_xform}.e[3]')
        rivet = create_rivet(edges, shape_direction=aim_axis,
                             item_ref_position=xform, name=plane_xform)
        cmds.parent(xform, rivet)
        rivet_and_plane_dict[xform] = {'rivet': rivet, 'plane': plane_xform}
    return rivet_and_plane_dict
