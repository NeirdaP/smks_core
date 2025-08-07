from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER

items = maya.cmds.ls(sl=True)
for item in items:
    LOGGER.debug('{}- {}'.format(SPACE, item))
    translate_value = maya.cmds.xform(item, q=True, r=True, t=True)
    tx = translate_value[0]
    LOGGER.debug('{}tx: {}'.format(SPACE * 2, tx))
    mult = maya.cmds.createNode('multDoubleLinear', name='{}_mult'.format(item))
    LOGGER.debug('{}mult: {}'.format(SPACE * 2, mult))
    maya.cmds.setAttr('{}.input1'.format(mult), tx * 0.1)
    maya.cmds.connectAttr('c_rope_anim.unfold', '{}.input2'.format(mult))
    maya.cmds.connectAttr('{}.output'.format(mult), '{}.tx'.format(item))
