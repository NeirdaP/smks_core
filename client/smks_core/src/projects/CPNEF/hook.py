import sys
import traceback

from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP
from smks_core.src.pipe.kabaret.common import (get_scene_info,
                                               update_vray_attr_from_asset)

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    ANIMATION_CONTROLLERS_SET)
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.core.display_layers import delete_empty_layers
from smks_core.src.maya.core.references_utils import import_references

# Core - Pymel
from smks_core.src.pymel.core.nodes.utils import lock_rig

# Local Imports
from .constants import ANIM_SET_NAME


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

    # Import from Ref ---------------------------------------------------------
    LOGGER.info('Importing references...')
    import_references()

    # Update Vray User Attribute ----------------------------------------------
    # concrete.update_vray_attr_from_asset(msh_grp=MSH_GRP)
    # -------------------------------------------------------------------------

    anim_set = ''
    if not cmds.objExists(ANIM_SET_NAME):
        from smks_core.src.maya.rigging.selection_sets import (
            create_pattern_set)
        anim_set = create_pattern_set(
            '*_anim', set_name=ANIM_SET_NAME,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(ANIM_SET_NAME)
    LOGGER.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = create_pattern_set(
        anim_set, set_name=ANIMATION_CONTROLLERS_SET,
        remove_name_pattern=None, fill_existing=True, delete_old=False)
    LOGGER.info('Created all_anim_set: {}'.format(all_anim_set))

    if cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        cmds.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    remove_anim_curves(anim_set_name=ANIMATION_CONTROLLERS_SET)

    # -------------------------------------------------------------------------

    # Rename BKSN from Asset
    base_bksn = 'ActorBase_BKSN'

    # Add character mod into ActorBase msh_grp
    set_members = cmds.sets(base_bksn, q=True)
    for member in set_members:
        if member != MSH_GRP:
            cmds.sets(member, rm=base_bksn)
            cmds.parent(member, MSH_GRP)

    if cmds.objExists(base_bksn):
        asset = get_scene_info('asset')
        LOGGER.info('Current asset: {}'.format(asset))
        asset_bksn = '{}_BKSN'.format(asset)
        LOGGER.info('A base_bksn has been found.')
        LOGGER.info('{}Renaming it into {}...'.format(SPACE, asset_bksn))
        cmds.rename(base_bksn, asset_bksn)

    # Update vrayUserAttr
    update_vray_attr_from_asset()

    lock_rig()

    # Remove empty layers
    delete_empty_layers()

except Exception:
    traceback.print_exc()

finally:
    LOGGER.info('End.\n{}'.format(BALISE))
###############################################################################


'''
import traceback

try:
    execfile('E:\system\profiles\simonk\Documents\_scripts\maya_tools\supa\projects\CPNEF\hook.py')
except Exception:
    traceback.print_exc()
'''
