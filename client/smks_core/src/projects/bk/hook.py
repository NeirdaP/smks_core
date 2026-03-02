import os
import sys
import traceback

import maya.cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.animation.utils import remove_anim_curves
from smks_core.src.maya.core.references_utils import import_references
from smks_core.src.maya.rigging.selection_sets import create_pattern_set

from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
    '__init__.py')

exec(compile(open(file_path).read(), file_path, 'exec'))

print('sys.path:')
for path in sys.path:
    print(path)

try:
    logger = LOGGER.getLogger('HOOK')
    handler = LOGGER.StreamHandler(sys.stdout)
    handler.setLevel(LOGGER.INFO)
    logger.addHandler(handler)

    from smks_core.src.pymel.core.nodes.utils import lock_rig

    # Import from Ref ---------------------------------------------------------
    import_references()

    # Update Vray User Attribute ----------------------------------------------
    update_vray_attr_from_asset()
    # -------------------------------------------------------------------------

    # Create BKSN -------------------------------------------------------------
    mesh_groups = maya.cmds.ls('msh_grp', sn=True)
    bksn_content = []
    if mesh_groups:
        bksn_content = mesh_groups
        amount = len(mesh_groups)
        if amount == 1:
            logger.info(
                "A mesh_group '{}' has been found. Adding it to bksn..."
                .format(mesh_groups[0]))
        else:
            logger.info(
                "{} mesh_groups have been found. Adding them to bksn..."
                .format(amount))
    else:
        bksn_content = maya.cmds.spaceLocator(n='default_bksn_content')

    add_to_BKSN(bksn_content)
    # -------------------------------------------------------------------------

    # Selection sets ----------------------------------------------------------
    full_body_anim_set_name = 'full_body_anim_set'
    anim_set_name = 'anim_set'
    all_anim_set_name = 'all_anim_set'

    if maya.cmds.objExists(full_body_anim_set_name):
        maya.cmds.rename(full_body_anim_set_name, all_anim_set_name)

    anim_set = ''
    if not maya.cmds.objExists(anim_set_name):
        # Update anim_set with facial controllers
        anim_set = create_pattern_set(
            '*_anim', set_name=anim_set_name,
            remove_name_pattern=None, fill_existing=True, delete_old=False)
    else:
        anim_set = str(anim_set_name)
    logger.info('Created anim_set: {}'.format(anim_set))

    all_anim_set = create_pattern_set(
        anim_set, set_name=all_anim_set_name,
        remove_name_pattern=None, fill_existing=True, delete_old=False)

    if maya.cmds.objExists("facial:*"):
        # Update anim_set with facial controllers
        facial_anim_set = create_pattern_set(
            'facial:*_anim', set_name='facial:anim_set',
            remove_name_pattern=None, fill_existing=True, delete_old=False)
        maya.cmds.sets(facial_anim_set, addElement=all_anim_set)
    # -------------------------------------------------------------------------

    # Animation Curves
    remove_anim_curves(anim_set_name=all_anim_set_name)
    # -------------------------------------------------------------------------

    # print ('[HOOK] Applying teeth_visiblity_patch...')
    # teeth_visibility_patch.run()

    lock_rig()

except Exception:
    traceback.print_exc()
