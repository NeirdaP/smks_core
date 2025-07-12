from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from maya import cmds

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION, DEFAULT_RIVET_SUFFIX)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE)
from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.rigging.utils import add_cancel_null
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.python.maths.vectors.data_formats import Vector3


def create_riveted_controllers(
        edges,
        cancel_null=False,
        core_name='new_rivet#',
        shape_type: MayaShapeType=MayaShapeType.LOCATOR,
        shape_preset: ShapePreset=ShapePreset.LOCATOR_THICK,
        item_ref_position='',
        rivet_suffix: str=DEFAULT_RIVET_SUFFIX,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        shape_direction: Vector3=DEFAULT_AIM_AXIS,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE):

    check_twist = True
    delete_tmp_curves = True

    cmds.undoInfo(openChunk=True)
    try:
        auto_select_cvs = True


        rivet_item = create_rivet(edges=edges, transform_type=transform_type,
                                  shape_type=shape_type,
                                  shape_preset=shape_preset,
                                  shape_direction=shape_direction,
                                  item_ref_position=item_ref_position,
                                  name=core_name, check_twist=check_twist,
                                  delete_tmp_curves=delete_tmp_curves,
                                  rivet_suffix=rivet_suffix)
        LOGGER.debug(f'Created rivet_item: {rivet_item}')

        rivet_anim_name = f'{rivet_item}_anim'
        rivet_anim = create_controller(core_name=core_name,
                                       transform_type=transform_type,
                                       shape_preset=shape_preset,
                                       shape_direction=shape_direction,
                                       # scale=scale,
                                       # ref_transform='',
                                       # matrix=matrix,
                                       naming_convention=naming_convention)

        LOGGER.debug(f'Created rivet_anim: {rivet_anim}')

        if cancel_null:
            LOGGER.info(f'{SPACE}Adding cancel_null...')
            root_null = add_cancel_null(rivet_anim)
        else:
            LOGGER.info(f'{SPACE}Adding regular null...')
            root_null = add_null(rivet_anim)

        rivet_name = str(rivet_item)
        root_null_name = str(root_null)

        # CMDS -----------------------------------------------------------
        cmds.pointConstraint(rivet_name, root_null_name)

        anim_grp_name = 'anim_grp'
        if not cmds.objExists(anim_grp_name):
            cmds.createNode(MayaXform.TRANSFORM.value, name=anim_grp_name)
        cmds.parent(root_null_name, anim_grp_name)

        rivet_grp = 'rivet_grp'
        if not cmds.objExists(rivet_grp):
            cmds.createNode(MayaXform.TRANSFORM.value, name=rivet_grp)
        cmds.parent(rivet_name, rivet_grp)

        cmds.setAttr(f'{root_null_name}.t', 0, 0, 0)

        if auto_select_cvs:
            cmds.select(f'{rivet_anim}.cv[*]', replace=True)

        cmds.refresh()
    finally:
        cmds.undoInfo(openChunk=False)

    return True
