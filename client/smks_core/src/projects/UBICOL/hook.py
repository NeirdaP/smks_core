"""Hook Module."""
import sys
import traceback

import maya.cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    ANIMATION_CONTROLLERS_SET)
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.core.references_utils import import_references
from smks_core.src.maya.rigging.selection_sets import create_pattern_set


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
logger.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    logger.info('Start...')
    from smks_core.src.projects.CPNEF import constants
    from smks_core.src.maya.rigging.utils import clean_rig
    from smks_core.src.pymel.core.nodes.utils import lock_rig

    # Set Env Variables from Project.Lib --------------------------------------
    ANIM_SET_NAME = "anim_set"

    # Update Vray User Attribute ----------------------------------------------
    # if 'prime' not in path_tools.get_scene_info('asset'):  # Done by Organ
    #     concrete.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

    anim_set = ''
    if not maya.cmds.objExists(ANIM_SET_NAME):
        # Update anim_set with facial controllers
        anim_set = create_pattern_set(
            '*_anim', set_name=ANIM_SET_NAME,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(ANIM_SET_NAME)
    logger.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = create_pattern_set(
        anim_set, set_name=ANIMATION_CONTROLLERS_SET,
        remove_name_pattern=None, fill_existing=True, delete_old=False)
    logger.info('Created all_anim_set: {}'.format(all_anim_set))

    if maya.cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        try:
            maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
        except Exception as e:
            print(e)
    # -------------------------------------------------------------------------

    # Animation Curves
    logger.info('all_anim_set: {}'.format(all_anim_set))
    remove_anim_curves(anim_set_name=all_anim_set)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    logger.info('Importing references...')
    import_references()

    clean_rig()
    lock_rig()

except Exception:
    traceback.print_exc()

finally:
    logger.info('End.\n{}'.format(BALISE))
###############################################################################
