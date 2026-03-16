import sys
import traceback

from maya import cmds

from smks_core.src.pipe.kabaret.common import get_scene_info
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.animation import remove_items_anim_curves

# GLOBAL VARIABLES ############################################################
#   PRINT VARIABLES
BALISE = '{0} HOOK {0}'.format('#' * 35)

print(BALISE)

# LOGGER SETTING ##############################################################
logger = LOGGER.getLogger('smks.sept_on')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

try:
    from smks_core.src.maya.rigging.utils import set_rotate_orders
    from smks_core.src.pymel.core.nodes.utils import lock_rig

    # Animation Curves --------------------------------------------------------
    remove_items_anim_curves(cmds.ls('*_anim', 'facial:*_anim'))
    # -------------------------------------------------------------------------

    # Update BKSN
    asset = get_scene_info('asset')
    LOGGER.info('Looking for BKSN...')
    bksns = cmds.ls('*_BKSN')
    if not bksns:
        msh_grp = 'msh_grp'
        LOGGER.info(
            'No BKSN could be found in the scene. Creating one from {}'
            .format(msh_grp))
        if not cmds.objExists(msh_grp):
            raise RuntimeError("No object nammed '{}' in the scene.".format(
                msh_grp))
        # Create BKSN if missing
        bksns.append(add_to_BKSN(msh_grp))
    elif len(bksns) > 1:
        raise RuntimeError(
            'More than one BKSN ({}) were found in the scene'.format(bksns))
    else:
        LOGGER.info('{}Updating _BKSN name...'.format(SPACE))
        new_bksn = cmds.rename(bksns[0], '{}_BKSN'.format(asset))
        LOGGER.info('{}Successfully renamed {} into {}'.format(
            SPACE * 2, bksns[0], new_bksn))

    # Update VrayUserAttr
    # concrete.update_vray_attr_from_asset()  # Done when baking Anim

    lock_rig()
    set_rotate_orders()


except Exception:
    traceback.print_exc()
