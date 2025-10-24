import maya.cmds as mc
from smks_core.src.smks_utils.logging import LOGGER


def update_anim_radius():
    LOGGER.info('updating anim_radius...')
    guides = mc.ls('*_guide')
    for guide in guides:
        animRad_attr = '.'.join([guide, 'animRadius'])
        radius_attr = '.'.join([guide, 'radius'])
        if mc.objExists(animRad_attr):
            value = mc.getAttr(radius_attr)
            mc.setAttr(animRad_attr, value)
            mc.setAttr(radius_attr, value * .25)
