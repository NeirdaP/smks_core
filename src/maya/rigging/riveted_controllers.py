from smks_core.src.logging import LOGGER, SPACE
import maya.cmds

from smks_core.src.maya.naming_conventions.constants import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE)
from smks_core.src.maya.nodes.dag.create import create_controller
from smks_core.src.maya.rigging.utils import add_cancel_null
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.rigging.rivet import create_rivet


def create_riveted_controllers(edges, cancel_null=False,
                               core_name='new_rivet#', shape_type='locator',
                               shape_preset='LocatorThick',
                               item_ref_position='',
                               naming_convention=DEFAULT_NAMING_CONVENTION,
                               shape_direction=DEFAULT_AIM_AXIS,
                               transform_type=DEFAULT_TRANSFORM_TYPE):

    check_twist = True
    delete_tmp_curves = True
    rivet_suffix = 'rivet'

    maya.cmds.undoInfo(openChunk=True)
    try:
        auto_select_cvs = True

        logger = LOGGER.getLogger("smks_core.rigging")
        logger.setLevel(LOGGER.INFO)

        rivet_item = create_rivet(edges=edges, transform_type=transform_type,
                                  shape_type=shape_type,
                                  shape_preset=shape_preset,
                                  shape_direction=shape_direction,
                                  item_ref_position=item_ref_position,
                                  name=core_name, check_twist=check_twist,
                                  delete_tmp_curves=delete_tmp_curves,
                                  rivet_suffix=rivet_suffix, )
        logger.debug('Created rivet_item: {}'.format(rivet_item))

        rivet_anim_name = '{}_anim'.format(rivet_item)
        rivet_anim = create_controller(core_name=core_name,
                                       transform_type=transform_type,
                                       shape_preset=shape_preset,
                                       shape_direction=shape_direction,
                                       # scale=scale,
                                       # ref_transform='',
                                       # matrix=matrix,
                                       naming_convention=naming_convention)
        # rivet_anim = curve_tools.build_curve(
        #     {'{}_anim'.format(name): shapes_dicts},
        #     suffix='', direction=direction)
        logger.debug('Created rivet_anim: {}'.format(rivet_anim))

        if cancel_null:
            logger.info('{}Adding cancel_null...'.format(SPACE))
            root_null = add_cancel_null(rivet_anim)
        else:
            logger.info('{}Adding regular null...'.format(SPACE))
            root_null, rivet_anim = add_null(rivet_anim)

        maya.cmds.pointConstraint(rivet_item, root_null)

        anim_grp = 'anim_grp'
        if not maya.cmds.objExists(anim_grp):
            maya.cmds.createNode('transform', name=anim_grp)
        maya.cmds.parent(root_null, anim_grp)

        rivet_grp = 'rivet_grp'
        if not maya.cmds.objExists(rivet_grp):
            maya.cmds.createNode('transform', name=rivet_grp)
        maya.cmds.parent(rivet_item, rivet_grp)

        maya.cmds.setAttr('{}.t'.format(root_null), 0, 0, 0)

        if auto_select_cvs:
            maya.cmds.select('{}.cv[*]'.format(rivet_anim), replace=True)

        maya.cmds.refresh()
    finally:
        maya.cmds.undoInfo(openChunk=False)

    return True
