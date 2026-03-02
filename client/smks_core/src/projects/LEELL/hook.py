"""EMIRATES HOOK SCRIPT Module."""
import sys
import maya.cmds
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.animation.utils import remove_anim_curves
from smks_core.src.maya.core.nodes.naming.utils import remove_all_namespaces
from smks_core.src.maya.core.references_utils import import_references
from smks_core.src.pymel.core.actor_utils import actorize
from smks_core.src.pymel.core.nodes.utils import lock_rig
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN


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
if not maya.cmds.objExists('c_position_anim'):
    group_names = ('ALL',)
    for group_name in group_names:
        if maya.cmds.objExists(group_name):
            actorize(group_name, add_username=add_username)
else:
    asset = get_scene_info('asset')
    update_vray_attr('msh_grp', asset, add_username=add_username)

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
