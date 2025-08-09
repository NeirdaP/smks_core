"""Hook Module."""
import sys
import traceback

import maya.cmds as mc

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation import remove_all_anim_curves
from smks_core.src.pipe.kabaret.burrow.assets import (get_asset,
                                                      get_asset_name,
                                                      get_asset_type)

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)

SCALE_TABLE = {'Giant': 11.5,
               'SkeletonKing': 12,
               'Goblin': 7.0,
               'SpearGoblin': 7.0,
               'Barbarian': 10.0,
               'Barbarian_LGT': 10.0,
               'King': 9.5,
               'ArcherQueen': 10.7,
               'HogRider': 10.0,
               'Skeleton': 7,
               'BabyDragon': 6.5,
               'Hog': 10.0,
               'Musketeer': 10.0,
               'GoldenKnight': 12.5}

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

try:
    # START ###################################################################
    logger.info('Start...')

    logger.info('Imports...')
    from smks_studio.flow.organ.project.bank.asset import Prop, Char, Set, Cam
    from smks_core.src.pipe import kabaret as kbt


    from smks_core.src.projects.Royale.royale_tools import (
        rig_color_switch, set_script_node)

    logger.info('Getting asset...')

    remove_all_anim_curves()

    asset = get_asset(flow_shad_anim)
    asset_name = get_asset_name(asset)
    asset_type = get_asset_type(asset)
    logger.info(f'Current Asset is named {asset_name} (type: {asset_type})')
    if asset_type is Prop:
        logger.info(f'{SPACE}Type {asset_type} detected')
    if asset_type is Char:
        logger.info(f'{SPACE}Type {asset_type} detected')
        scale_value = SCALE_TABLE.get(asset_name, None)
        if scale_value is None:
            logger.info(f'{SPACE * 2}Could not find {asset_name} in '
                        f'scale_table...')
        logger.info(f'{SPACE * 2}Applying Scale...')

        scale_attrs = {'placer_Ctrl': 'Character_Scale',
                       'superROOT': 'globalScale',
                       'c_position_anim': 'lineupSize'}
        for controller in list(scale_attrs.keys()):
            if mc.objExists(controller):

                # Set Global Scale
                attr = scale_attrs.get(controller)
                attribute = f'{controller}.{attr}'
                if not mc.objExists(attribute):
                    raise AttributeError(
                        'Controller \'{}\' has no \'{}\' attribute'.format(
                            controller, attribute))
                mc.setAttr(attribute, scale_value)
                logger.info(f'{SPACE * 2}Applied scale {scale_value} to '
                            f'{attribute}')

                # royale_tools.set_script_job(
                #     color_attribute, vray_attr_holder, asset)
                if mc.objExists('switchcolor'):
                    rig_color_switch(asset)
                    set_script_node()

            else:
                logger.info(f'{SPACE * 2}Controller \'{controller}\' does not '
                            f'exist.')
    if asset_type is Set:
        logger.info(f'{SPACE}Type {asset_type} detected')
    if asset_type is Cam:
        logger.info(f'{SPACE}Type {asset_type} detected')

except Exception:
    traceback.print_exc()
finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################

logger.removeHandler(handler)
