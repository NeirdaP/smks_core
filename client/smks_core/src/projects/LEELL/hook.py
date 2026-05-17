"""EMIRATES HOOK SCRIPT Module."""
import sys
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP
from smks_core.src.pipe.kabaret.common import get_scene_info
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

# Core - Maya
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.core.nodes.naming.utils import remove_all_namespaces
from smks_core.src.maya.core.references_utils import import_references

# Core - Pymel
from smks_core.src.pymel.core.actor_utils import actorize
from smks_core.src.pymel.core.nodes.utils import lock_rig


# Logger ----------------------------------------------------------------------
logger = LOGGER.getLogger('hook')
handler = LOGGER.StreamHandler(sys.stdout)
formatter = LOGGER.Formatter('[HOOK] [%(levelname)s] -> %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(LOGGER.INFO)

# Import References -----------------------------------------------------------
logger.info('Importing references...')
import_references()

# Remove Namespaces -----------------------------------------------------------
logger.info('Removing all Namespaces...')
remove_all_namespaces()

add_username = True
if not cmds.objExists('c_position_anim'):
    group_names = ('ALL',)
    for group_name in group_names:
        if cmds.objExists(group_name):
            actorize(group_name, add_username=add_username)
else:
    asset = get_scene_info('asset')
    update_vray_attr(MSH_GRP, asset, add_username=add_username)

# Update BKSN -----------------------------------------------------------------
logger.info('Updating BKSN...')
bksn = add_to_BKSN()
logger.info('bksn: {}'.format(bksn))

# Animation Curves --------------------------------------------------------
remove_anim_curves()
# -------------------------------------------------------------------------

# Lock Rig -----------------------------------------------------------------
lock_rig()
# -------------------------------------------------------------------------

logger.info('Hook Done.')
