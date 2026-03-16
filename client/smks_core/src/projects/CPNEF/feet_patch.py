import maya.cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.linguistics.naming_utils import (
    get_matching_item_to_snap)

from smks_core.src.pymel.core.create_placed_item import create_placed_clones
from smks_core.src.pymel.core.nodes.dag.utils import snap_by_name_pattern


def patch_thumbs():
    if not maya.cmds.ls(sl=True):
        LOGGER.warning('Nothing selected.')
    snap_by_name_pattern(constraint=True, force_unlock=True)


def patch_foot(unparent_items: list, const_relatives: list,
               norm_relatives:list):

    stored_parents = []
    if unparent_items:
        for item in unparent_items:
            LOGGER.debug('getting item {} relatives...'.format(item))
            stored_parent = maya.cmds.listRelatives(item, p=True)[0]
            maya.cmds.parent(item, world=True)
            stored_parents.append(stored_parent)
    maya.cmds.select(const_relatives, replace=True)
    snap_by_name_pattern(constraint=True, force_unlock=True)

    LOGGER.debug('norm_relatives: {}'.format(norm_relatives))
    maya.cmds.select(norm_relatives, replace=True)
    snap_by_name_pattern(constraint=False, force_unlock=True)

    if stored_parents:
        for unparented, stored_parent in zip(
                unparent_items, stored_parents):
            LOGGER.debug(f'Reparenting {unparented} to {stored_parent}...')
            maya.cmds.parent(unparented, stored_parent)


def run(side='L', patch=False):
    unparent_items = [
        '{}_rf_02_ctrl_child'.format(side),
        '{}_rf_03_ctrl_child'.format(side)]

    norm_relatives = [
        # '{}_ankle_jnt_new_loc'.format(side),
        # '{}_foot_fk_new_loc'.format(side),
        # '{}_foot_fk_end_new_loc'.format(side),
        # '{}_foot_02_ikHandle_grp_new_loc'.format(side),
        # '{}_foot_03_ikHandle_grp_new_loc'.format(side),
        # '{}_foot_ik_new_loc'.format(side),
        # '{}_foot_ik_end_new_loc'.format(side),
        # '{}_ankle_loc_new_loc'.format(side),
        '{}_footPinky_01_oGrp_new_loc'.format(side),
        '{}_footPinky_02_oGrp_new_loc'.format(side),
        '{}_foot_ring_01_oGrp_new_loc'.format(side),
        '{}_foot_ring_02_oGrp_new_loc'.format(side),
        '{}_footMiddle_01_oGrp_new_loc'.format(side),
        '{}_footMiddle_02_oGrp_new_loc'.format(side),
        '{}_footIndex_01_oGrp_new_loc'.format(side),
        '{}_footIndex_02_oGrp_new_loc'.format(side)]

    const_relatives = []
    #     '{}_rf_rotR_loc_new_loc'.format(side),
    #     '{}_rf_rotL_loc_new_loc'.format(side),
    #     '{}_rf_02_grp_new_loc'.format(side),
    #     '{}_rf_03_grp_new_loc'.format(side),
    #     '{}_foot_loc_new_loc'.format(side),]

    for item_list in [unparent_items, norm_relatives, const_relatives]:
        for item in item_list:
            if not maya.cmds.objExists(item):
                LOGGER.debug('item {} does not exist'.format(item))
                for step in ['new', 'old']:
                    matching_item = get_matching_item_to_snap(item)
                    maya.cmds.select(matching_item, replace=True)
                    create_placed_clones(suffix=f'_{step}_loc',
                                         constraint=True)

    if patch:
        patch_foot(unparent_items=unparent_items,
                   const_relatives=const_relatives,
                   norm_relatives=norm_relatives)
