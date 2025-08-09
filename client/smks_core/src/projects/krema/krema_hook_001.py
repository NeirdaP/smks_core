import os
import sys
from smks_core.src.logging.singletons import LOGGER
import traceback
import maya.cmds

from smks_core.src.maya.animation import remove_anim_curves
from smks_core.src.maya.references.cmds import import_references
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

# from smks_core.src.maya.animation import remove_anim_curves
# from smks_core.src.maya.references.cmds import import_references
# from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
        '__init__.py')

exec(compile(open(file_path).read(), file_path, 'exec'))

print('sys.path:')
for path in sys.path:
    print(path)

try:
    logger = LOGGER.getLogger('HOOK')


    from smks_core.src.maya import clean_scene
    from smks_core.src.maya import create_pattern_set

    from smks_core.src.projects.krema import maps, vray_tools

    logger.info('file: {}'.format(__file__))

    # Update Vray User Attribute
    update_vray_attr_from_asset()

    anim_set_name = 'all_anim_set'
    anim_set = create_pattern_set('*_anim', set_name=anim_set_name,
                                  remove_name_pattern=None, fill_existing=True,
                                  delete_old=False)

    # Animation Curves
    remove_anim_curves(anim_set_name=anim_set)
    # -------------------------------------------------------------------------

    # Import from Ref ---------------------------------------------------------
    import_references()

    # Create BKSN -------------------------------------------------------------
    mesh_groups = maya.cmds.ls('msh_grp', sn=True)
    bksn_content = []
    if mesh_groups:
        bksn_content = mesh_groups
        amount = len(mesh_groups)
        if amount == 1:
            logger.info(f"A mesh_group '{mesh_groups[0]}' has been found. "
                        f"Adding it to bksn...")
        else:
            logger.info(f"{amount} mesh_groups have been found. Adding them "
                        f"to bksn...")
    else:
        bksn_content = maya.cmds.spaceLocator(n='default_bksn_content')

    add_to_BKSN(bksn_content)
    # -------------------------------------------------------------------------

    maps.assign_proper_map()

    clean_scene()

    # Hide cube_msh
    maya.cmds.setAttr('cube_msh.v', 0)

    maya.cmds.setAttr('c_mouth_anim_ADL.input2', 60)

    # Vray Tools
    vray_tools.initialize()
    vray_tools.setup_shd()

except Exception:
    traceback.print_exc()
