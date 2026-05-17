# Standard Libraries
import os
import sys
import traceback

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Pipe
from smks_core.src.pipe.constants import MSH_GRP
from smks_core.src.pipe.kabaret.organ.bksn import add_to_BKSN

# Core - Maya
from smks_core.src.maya.core.animation.utils import remove_anim_curves
from smks_core.src.maya.core.nodes.attributes.lock_utils import lock_attributes
from smks_core.src.maya.core.nodes.cameras import (get_scene_image_planes,
                                                   get_scene_cameras)


file_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk',
        '__init__.py')

print('sys.path:')
for path in sys.path:
    print(path)

try:
    logger = LOGGER.getLogger('HOOK')

    from smks_core.src.projects.entomon import (disable_dynamics,
                                                restore_sprite_atlas_path)

    logger.info('file: {}'.format(__file__))

    # Clean Image Planes
    image_planes = get_scene_image_planes()
    logger.info("Deleting '{}' image plane.".format(len(image_planes)))
    cmds.delete(image_planes)
    # -------------------------------------------------------------------------

    # Clean Cameras
    cameras = get_scene_cameras()
    for camera in cameras:
        logger.info("setting '{}' camera's visiblity to 0".format(camera))
        cmds.setAttr('{}.v'.format(camera), 0)
    # -------------------------------------------------------------------------

    # Remove Dynamics
    disable_dynamics.disable_dynamics()
    # -------------------------------------------------------------------------

    # Animation Curves
    remove_anim_curves(anim_set_name='control_set')
    # -------------------------------------------------------------------------

    # Create BKSN -------------------------------------------------------------
    mesh_groups = cmds.ls(MSH_GRP, 'Geometry', sn=True)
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
        bksn_content = cmds.spaceLocator(n='default_bksn_content')

    add_to_BKSN(bksn_content)
    # -------------------------------------------------------------------------

    # Lock Joints -------------------------------------------------------------

    joints = cmds.ls('FK*_?', type='joint', sn=True)
    set_members = cmds.sets('control_set', q=True)
    logger.info('joints: {}'.format(joints))
    logger.info('set_members: {}'.format(set_members))

    for jnt in joints:
        print('{}- {}'.format(SPACE, jnt))
        if jnt not in set_members:
            for attr in ('t', 'r', 's'):
                for axis in ('x', 'y', 'z'):
                    attr_name = '{}.{}{}'.format(jnt, attr, axis)
                    logger.info('{}- {}'.format(SPACE * 2, attr_name))
                    lock_attributes((attr_name,))
    # -------------------------------------------------------------------------

    # Restore sprite atlas path -----------------------------------------------
    restore_sprite_atlas_path.run()
    # -------------------------------------------------------------------------

    # # Test ------------------------------------------------------------------
    # test = 0
    # if test:
    #     cmds.group(em=True, n='Hook Applyied')
    # # -----------------------------------------------------------------------

    # update_face_atlas_infos()
    print('\n{0}Hook Finished{0}'.format('-' * 79))

except Exception:
    traceback.print_exc()
