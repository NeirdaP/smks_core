from maya import cmds

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

items = cmds.ls(sl=True)
for item in items:
    LOGGER.debug('{}- {}'.format(SPACE, item))
    translate_value = cmds.xform(item, q=True, r=True, t=True)
    tx = translate_value[0]
    LOGGER.debug('{}tx: {}'.format(SPACE * 2, tx))
    mult = cmds.createNode('multDoubleLinear', name='{}_mult'.format(item))
    LOGGER.debug('{}mult: {}'.format(SPACE * 2, mult))
    cmds.setAttr('{}.input1'.format(mult), tx * 0.1)
    cmds.connectAttr('c_rope_anim.unfold', '{}.input2'.format(mult))
    cmds.connectAttr('{}.output'.format(mult), '{}.tx'.format(item))
