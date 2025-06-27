from typing import List, Dict

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  set_world_matrix)
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_types


def create_plane(aim_axis, xform) -> str:
    plane_xform, node = cmds.polyPlane(axis=aim_axis, subdivisionsWidth=1,
                                       subdivisionsHeight=1,
                                       n=f'{xform}_rivet_geo')
    set_world_matrix(plane_xform, get_world_matrix(xform))
    return plane_xform


@undoable
def link_to_rivet_on_plane(
        aim_axis: Vector3, xforms: List[str],
        rig_mode: RigModeName=RigModeName.HIERARCHY) \
        -> Dict[str, Dict[str, str]]:
    """
    for each transform node:
    - create a plane with the ame world matrix
    - stick a rivet at its center
    - link (using rig_mode Hierarchy or ParentConstraint) the xforms to
    their corresponding rivet.

    Returns:
        Dict

    Raises:
        NotImplementedError: if RigMode is different from HIERARCHY or
        PARENT_CONSTRAINT.
    """
    check_types(xforms, str, 'xforms')
    LOGGER.info(f'plane_normal: {aim_axis}')
    rivet_and_plane_dict = {}
    for xform in xforms:
        plane_xform = create_plane(aim_axis, xform)
        edges = cmds.ls(f'{plane_xform}.e[0]', f'{plane_xform}.e[3]')
        rivet = create_rivet(edges, shape_direction=aim_axis,
                             item_ref_position=xform, name=plane_xform)

        if rig_mode is RigModeName.HIERARCHY:
            cmds.parent(xform, rivet)
        elif rig_mode is RigModeName.PARENT_CONSTRAINT:
            cmds.parentConstraint(rivet, xform, mo=True)
        else:
            raise NotImplementedError(f'rig_mode: {rig_mode} is not yet '
                                      f'supported.')

        rivet_and_plane_dict[xform] = {'rivet': rivet, 'plane': plane_xform}
    return rivet_and_plane_dict
