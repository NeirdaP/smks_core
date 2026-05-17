# Standard Libraries
import sys
import traceback

# Maya
from maya import cmds

from smks_core.src.maya.core.nodes.transform_utils import _set_rotate_orders
# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER, get_

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP
from smks_core.src.pipe.kabaret.common import get_scene_info
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

# Core - Maya
from smks_core.src.maya.core.animation import remove_items_anim_curves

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
    from smks_core.src.maya.rigging.utils import get_controllers
    from smks_core.src.pymel.core.nodes.utils import lock_rig

    # Animation Curves --------------------------------------------------------
    remove_items_anim_curves(cmds.ls('*_anim', 'facial:*_anim'))
    # -------------------------------------------------------------------------

    # Update BKSN
    asset = get_scene_info('asset')
    LOGGER.info('Looking for BKSN...')
    bksns = cmds.ls('*_BKSN')
    if not bksns:
        LOGGER.info(f'No BKSN could be found in the scene. Creating one from '
                    f'{MSH_GRP}')
        if not cmds.objExists(MSH_GRP):
            raise RuntimeError(f"No object named '{MSH_GRP}' in the scene.")
        # Create BKSN if missing
        bksns.append(add_to_BKSN(MSH_GRP))
    elif len(bksns) > 1:
        raise RuntimeError(
            'More than one BKSN ({}) were found in the scene'.format(bksns))
    else:
        LOGGER.info(f'{SPACE}Updating _BKSN name...')
        new_bksn = cmds.rename(bksns[0], f'{asset}_BKSN')
        LOGGER.info(f'{get_(2)}Successfully renamed {bksns[0]} into '
                    f'{new_bksn}')

    # Update VrayUserAttr
    # concrete.update_vray_attr_from_asset()  # Done when baking Anim

    lock_rig()
    _set_rotate_orders(get_controllers())


except Exception:
    traceback.print_exc()
