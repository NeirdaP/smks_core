"""sticker face patch module."""
import os

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Pymel
from smks_core.src.pymel.core.nodes.attributes.utils import add_attr


def switch_asset(declination, generic='FrozenSisters'):
    """
    Switch stickerface texture paths.

    According to given declination asset name.
    """
    diffuse_path = os.path.join(
        'P:',
        os.path.sep,
        'kabaret_projects',
        'disneybounce',
        'WORK',
        'banks',
        'Bank',
        'CHARS',
        declination,
        'shad_render',
        'maps',
        '{}_1001_Diffuse.png'.format(declination.lower()))

    atlas_path = os.path.join(
        'P:',
        os.path.sep,
        'kabaret_projects',
        'disneybounce',
        'WORK',
        'banks',
        'Bank',
        'CHARS',
        declination,
        'shad_render',
        'maps',
        'atlas',
        'atlas.png')

    settings = (
        ('face_anim_root.asset_name', declination),
        ('anna_1001_diffuse.fileTextureName', diffuse_path),
        ('atlas.fileTextureName', atlas_path),
    )
    for attribute, value in settings:
        LOGGER.info("Setting attribute '{}' 's value to: '{}'...")
        cmds.setAttr(attribute, value, type="string")


def patch_twist():
    """Patch stickerface rig to take twist into account."""
    get_rotate_nodes = cmds.ls('*_get_rotate')
    for get_rotate_node in get_rotate_nodes:
        LOGGER.info('get_rotate_node: {}'.format(get_rotate_node))
        anim = '{}_anim'.format(get_rotate_node.split('_')[0])
        if not cmds.objExists(anim):
            LOGGER.warning('{}anim {} does not exist'.format(SPACE, anim))
        LOGGER.info('{}anim: {}'.format(SPACE, anim))
        LOGGER.info('{}Connecting {} -> {}...'.format(
            SPACE * 2, anim, get_rotate_node))

        twist_attr = add_attr(anim, 'double', 'twist')
        cmds.connectAttr(twist_attr, '{}.rotate_z'.format(get_rotate_node))
