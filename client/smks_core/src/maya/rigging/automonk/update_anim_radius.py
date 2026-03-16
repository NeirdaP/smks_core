from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER


def update_anim_radius():
    LOGGER.info('updating anim_radius...')
    guides = cmds.ls('*_guide')
    for guide in guides:
        animRad_attr = '.'.join([guide, 'animRadius'])
        radius_attr = '.'.join([guide, 'radius'])
        if cmds.objExists(animRad_attr):
            value = cmds.getAttr(radius_attr)
            cmds.setAttr(animRad_attr, value)
            cmds.setAttr(radius_attr, value * .25)
