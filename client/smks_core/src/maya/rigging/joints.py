import maya.cmds as mc
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.linguistics.naming_conventions import SideName


def mimic_skeleton(old, new):
    """Mimic HIK skeleton from an old character to a new character."""
    # old = 'ace'
    # new = 'ref'

    new_joints = mc.ls(mc.listConnections(new, p=False), type='joint')
    missing_old_joints = []
    for new_jnt in new_joints:
        LOGGER.info('{}- {}'.format(SPACE, new_jnt))

        old_jnt = new_jnt.replace(new, old)
        LOGGER.info('{}- {}'.format(SPACE, old_jnt))

        LOGGER.info('{}, {}'.format(new_jnt, old_jnt))

        if mc.objExists(old_jnt):
            for attr in ('t', 'r', 's', 'jo'):
                values = mc.getAttr('{}.{}'.format(old_jnt, attr))[0]
                LOGGER.info('values: {}'.format(values))
                mc.setAttr('{}.{}'.format(new_jnt, attr), *values)
        else:
            LOGGER.info('{}old_jnt {} is missing.'.format(SPACE, old_jnt))
            missing_old_joints.append(old_jnt)

    if missing_old_joints:
        LOGGER.info('{} old joints are missing:'.format(
            len(missing_old_joints)))
        for jnt in missing_old_joints:
            LOGGER.info('{}- {}'.format(SPACE, jnt))


def set_joint_side(item, side_override):
    if side_override == SideName.EXPLICIT_CENTER:
        side = str(SideName.CENTER)
    else:
        side = str(side_override)
    item.side.set(side.capitalize())
