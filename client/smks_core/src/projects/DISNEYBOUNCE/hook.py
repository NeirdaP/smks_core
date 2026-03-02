# Standard Libraries
import sys
import traceback

# Core
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger()
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# LOG SYS.PATH ################################################################
LOGGER.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    LOGGER.info('Start...')
    from smks_core.src.maya.animation.utils import remove_anim_curves
    from smks_core.src.maya.core.references_utils import import_references
    from smks_core.src.pymel.core.nodes.utils import lock_rig
    from smks_core.src.pymel.core.squash_rig_builder import patch_squash

    from smks_core.src.projects.DISNEYBOUNCE import lib
    from smks_core.src.projects.DISNEYBOUNCE import sticker_switch
    from smks_core.src.pipe.kabaret.common import get_scene_info

    # Set Env Variables from Project.Lib --------------------------------------
    # ANIM_SET_NAME = str(lib.ANIM_SET_NAME)
    ALL_ANIM_SET_NAME = str(lib.ALL_ANIM_SET_NAME)
    # MSH_GRP = str(lib.MSH_GRP)

    # Import from Ref ---------------------------------------------------------
    LOGGER.info('Importing references...')
    import_references()
    # -------------------------------------------------------------------------

    # Update Vray User Attribute ----------------------------------------------
    # concrete.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

    # anim_set = ''
    # if not maya.cmds.objExists(ANIM_SET_NAME):
    #     # Update anim_set with facial controllers
    #     anim_set = selection_sets.create_pattern_set(
    #         '*_anim', set_name=ANIM_SET_NAME,
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    # else:
    #     anim_set = str(ANIM_SET_NAME)
    # LOGGER.info('Created anim_set: {}'.format(anim_set))

    # all_anim_set = selection_sets.create_pattern_set(
    #     anim_set, set_name=ALL_ANIM_SET_NAME,
    #     remove_name_pattern=None, fill_existing=True, delete_old=False)
    # LOGGER.info('Created all_anim_set: {}'.format(all_anim_set))

    # if maya.cmds.objExists("facial:*"):
    #     # Update anim_set with facial controllers
    #     facial_anim_set = selection_sets.create_pattern_set(
    #         'facial:*_anim', set_name='facial:anim_set',
    #         remove_name_pattern=None, fill_existing=True, delete_old=False)
    #     maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # # -----------------------------------------------------------------------

    # Animation Curves --------------------------------------------------------
    remove_anim_curves()
    # -------------------------------------------------------------------------

    # Patch Squash ------------------------------------------------------------
    patch_squash()
    # -------------------------------------------------------------------------

    if get_scene_info('asset_type') == 'CHARS':
        print("Asset is a 'CHAR': Patching Twist...")
        sticker_switch.patch_twist()

    # Lock Rig ----------------------------------------------------------------
    lock_rig()
    # -------------------------------------------------------------------------

    # base_bksn = 'ActorBase_BKSN'
    # if maya.cmds.objExists(base_bksn):
    #     asset = concrete.get_scene_info('asset')
    #     LOGGER.info('Current asset: {}'.format(asset))
    #     asset_bksn = '{}_BKSN'.format(asset)
    #     LOGGER.info('A base_bksn has been found.')
    #     LOGGER.info('{}Renaming it into {}...'.format(SPACE, asset_bksn))
    #     maya.cmds.rename(base_bksn, asset_bksn)

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
###############################################################################
