import maya.cmds
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


def create_smart_slaves():
    logger = LOGGER.getLogger('maya_tools')

    selected_joints = maya.cmds.ls(sl=True)

    logger.debug('selected_joints:')
    for jnt in selected_joints:
        logger.debug('{}- {}'.format(SPACE, jnt))
        flat_slave_name = jnt.replace('connected', 'flat_slave')
        flat_slave = maya.cmds.duplicate(jnt, po=True, name=flat_slave_name)[0]
        logger.debug('flat_slave: {}'.format(flat_slave))

        maya.cmds.parent(flat_slave, w=True)

        maya.cmds.parentConstraint(jnt, flat_slave, skipTranslate='z')
