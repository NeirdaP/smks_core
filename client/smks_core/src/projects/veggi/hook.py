import sys

import traceback

# Core - Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    ANIMATION_CONTROLLERS_SET)

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)

SCALE_TABLE = {'CarrotsBale': 0.594,
               'RadishBale': 0.385,
               'Pineapple': 0.651,
               'Grape_S4': 0.589,
               'Pear': 2.809,
               'EatenPear': 2.809,
               'Apple_S4': 0.794,
               'HoloDome': 1.312,
               'HoloSun': 0.748,
               'Endive': 0.479,
               'Tablet': 1.332,
               'AppleBasket': 0.741,
               'WatermelonSlice': 0.644,
               'EatenWatermelon': 0.644,
               'MagnifyingGlass': 1.166,
               'CarrotsPot': 1.086,
               'CeleryPot': 1.086,
               'CucumbersPot': 1.086,
               'PeppersPot': 1.086,
               'ButternutSquash': 1.363,
               'FruitsCrate': 1.242,
               'EatenMelon': 0.77,
               'Melon': 0.77,
               'MelonCut': 0.718,
               'Mango': 4.62,
               'Controller': 1.4,
               'Strawberry': 1.15,
               'Plum': 0.93,
               'EatenPlum': 0.93,
               'Liana': 1.76,
               'Watermelon': 0.42,
               'PopcornPot': 1.428,
               'BowlRadishChilliPepperOnion': 1.45,
               'ChilliPepper': 1.25}
POSITION_ANIM = 'c_position_anim'


print(BALISE)

# LOGGER SETTING ##############################################################
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

try:
    from smks_studio.flow.organ.project.bank.asset import Prop, Char

    from smks_core.src.maya.core.animation.utils import remove_anim_curves
    from smks_core.src.maya.core.references_utils import import_references
    from smks_core.src.pymel.core.nodes.attributes.utils import (
        add_scale_attributes)
    from smks_core.src.pymel.core.nodes.utils import lock_rig
    from smks_core.src.maya.rigging.selection_sets import create_pattern_set
    from smks_core.src.pipe.kabaret.burrow.assets import (get_asset,
                                                          get_asset_name,
                                                          get_asset_type)
    from smks_core.src.projects import run

    logger.info('file: {}'.format(__file__))
    asset = get_asset(flow_shad_anim)
    asset_name = get_asset_name(asset)
    asset_type = get_asset_type(asset)
    logger.info(f'Current Asset is named {asset_name} (type: {asset_type})')
    if asset_type is Prop:
        logger.info(f'{SPACE}Type {asset_type} detected')
    if asset_type is Char:
        logger.info(f'{SPACE}Type {asset_type} detected')

    # Update Vray User Attribute ----------------------------------------------
    msh_grps = pm.ls(MSH_GRP, type='transform')
    bksn_content = []
    # for msh_grp in msh_grps:
    #     kabaret.update_item_vray_attr_from_asset(msh_grp, asset)
    # -------------------------------------------------------------------------

    # Create BKSN -------------------------------------------------------------
    if msh_grps:
        bksn_content = msh_grps
        amount = len(msh_grps)
        if amount == 1:
            logger.info(
                "A mesh_group '{}' has been found. Adding it to bksn..."
                .format(msh_grps[0]))
        else:
            logger.info(
                "{} mesh_groups have been found. Adding them to bksn..."
                .format(amount))
    else:
        bksn_content = cmds.spaceLocator(n='default_bksn_content')

    add_to_BKSN(asset, bksn_content)
    # -------------------------------------------------------------------------

    # Selection sets ----------------------------------------------------------
    full_body_anim_set_name = 'full_body_anim_set'
    anim_set_name = 'anim_set'
    all_anim_set_name = ANIMATION_CONTROLLERS_SET

    if cmds.objExists(full_body_anim_set_name):
        cmds.rename(full_body_anim_set_name, all_anim_set_name)

    anim_set = ''
    if not cmds.objExists(anim_set_name):
        # Update anim_set with facial controllers
        anim_set = create_pattern_set('*_anim',
                                      set_name=anim_set_name,
                                      remove_name_pattern=None,
                                      fill_existing=True, delete_old=False)
    else:
        anim_set = str(anim_set_name)
    logger.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = create_pattern_set(anim_set, set_name=all_anim_set_name,
                                      remove_name_pattern=None,
                                      fill_existing=True, delete_old=False)

    if cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = create_pattern_set('facial:*_anim',
                                             set_name='facial:anim_set',
                                             remove_name_pattern=None,
                                             fill_existing=True,
                                             delete_old=False)
        cmds.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    remove_anim_curves(anim_set_name=all_anim_set_name)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    import_references()

    logger.info('Applying teeth_visiblity_patch...')
    run()

    # Scale
    scale_value = SCALE_TABLE.get(asset_name, None)
    if scale_value is None:
        logger.info('{}Could not find {} in scale_table...'.format(
            SPACE * 2, asset_name))
    logger.info('{}Applying Scale...'.format(SPACE * 2))
    lineup_attributes = ['{}.lineupSize'.format(POSITION_ANIM)]
    for attribute in lineup_attributes:
        if not cmds.objExists(attribute):
            logger.info('{}Attribute {} does not exist.'.format(
                SPACE * 2, attribute))
            add_scale_attributes(pm.PyNode(POSITION_ANIM))

        logger.info('{}Applying scale {} to {}...'.format(
            SPACE * 2, scale_value, attribute))
        cmds.setAttr(attribute, scale_value, lock=True)
        logger.info('{}Applied scale {} to {}'.format(
            SPACE * 3, scale_value, attribute))

    lock_rig()

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
