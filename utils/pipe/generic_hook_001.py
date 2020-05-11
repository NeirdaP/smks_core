import maya.cmds
import traceback
import logging
import sys
import os

file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
    '__init__.py')
execfile(file_path)

print 'sys.path:'
for path in sys.path:
    print path

try:
    from smks_core.utils.maya import animation
    from smks_core.utils.rigging import selection_sets
    from smks_core.utils.pipe import tools

    logger = logging.getLogger('HOOK')
    logger.info("VERSION: generic_hook_001.py")

    auto_bksn = 1

    if auto_bksn:
        # Create BKSN
        mesh_groups = maya.cmds.ls('msh_grp', sn=True)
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
            tools.add_to_BKSN(mesh_groups)

    # update_anim_set
    asset_name = tools.get_scene_info('asset')
    selection_sets.create_pattern_set(
        '*_anim', set_name='control_set'.format(asset_name),
        remove_name_pattern=None, fill_existing=True, delete_old=False)

    # Animation Curves
    animation.remove_anim_curves(anim_set_name='control_set')

    # Test --------------------------------------------------------------------
    test = 0
    if test:
        maya.cmds.group(em=True, n='Hook Applyied')
    # --------------------------------------------------------------------------

except Exception:
    traceback.print_exc()
