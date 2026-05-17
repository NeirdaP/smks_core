import sys
import traceback

# Maya
import maya.cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.constants import SPACE

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    ANIMATION_CONTROLLERS_SET)
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.core.references_utils import import_references

# Core - Pipe
from smks_core.src.pipe.kabaret.common import update_vray_attr_from_asset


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
logger.setLevel(LOGGER.DEBUG)

# LOG SYS.PATH ################################################################
LOGGER.debug('sys.path:')
for path in sys.path:
    logger.debug('{}- {}'.format(SPACE, path))

try:
    # START ###################################################################
    LOGGER.info('Start...')
    from smks_core.src.maya.rigging.selection_sets import create_pattern_set

    from smks_core.src.pymel.core.nodes.utils import lock_rig

    from smks_core.src.projects.CPNEF import constants

    # Set Env Variables from Project.Lib --------------------------------------

    # Update Vray User Attribute ----------------------------------------------
    update_vray_attr_from_asset()
    # -------------------------------------------------------------------------

    anim_set = ''
    if not maya.cmds.objExists(ANIMATION_CONTROLLERS_SET):
        # Update anim_set with facial controllers
        anim_set = create_pattern_set(
            '*_anim', set_name=ANIMATION_CONTROLLERS_SET,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = ANIMATION_CONTROLLERS_SET
    LOGGER.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = create_pattern_set(
        anim_set, set_name=ANIMATION_CONTROLLERS_SET,
        remove_name_pattern=None, fill_existing=True, delete_old=False)
    LOGGER.info('Created all_anim_set: {}'.format(all_anim_set))

    if maya.cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    remove_anim_curves(anim_set_name=ANIMATION_CONTROLLERS_SET)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    LOGGER.info('Importing references...')
    import_references()

    lock_rig()

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
################################################################################
