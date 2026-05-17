# Standard Libraries
import os
import traceback

# Maya
import maya.cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.rigging.selection_sets import create_pattern_set

# Local Relative Imports
from .constants import MSH_GRP
from .kabaret.common import get_scene_info
from .kabaret.organ.bksn import add_to_BKSN


file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
        '__init__.py')
exec(compile(open(file_path).read(), file_path, 'exec'))

try:

    logger = LOGGER.getLogger('HOOK')
    logger.info("VERSION: generic_hook_001.py")

    auto_bksn = 1

    if auto_bksn:
        # Create BKSN
        mesh_groups = maya.cmds.ls(MSH_GRP, sn=True)
        if mesh_groups:
            amount = len(mesh_groups)
            if amount == 1:
                logger.info(
                    "A mesh_group '{}' has been found. Adding it to bksn..."
                    .format(mesh_groups[0]))
            else:
                logger.info(
                    "{} mesh_groups have been found. Adding them to bksn..."
                    .format(amount))
            add_to_BKSN(mesh_groups)

    # update_anim_set
    asset_name = get_scene_info('asset')
    create_pattern_set(
        '*_anim', set_name='control_set'.format(asset_name),
        remove_name_pattern=None, fill_existing=True, delete_old=False)

    # Animation Curves
    remove_anim_curves(anim_set_name='control_set')

    # Test --------------------------------------------------------------------
    test = 0
    if test:
        maya.cmds.group(em=True, n='Hook Applyied')
    # --------------------------------------------------------------------------

except Exception:
    traceback.print_exc()
