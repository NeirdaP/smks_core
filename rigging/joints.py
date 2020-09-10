import maya.cmds as mc
import logging

SPACE = ' ' * 4


def mimic_skeleton(old, new):
    """Mimic HIK skeleton from an old character to a new character."""
    # old = 'ace'
    # new = 'ref'

    new_joints = mc.ls(mc.listConnections(new, p=False), type='joint')
    missing_old_joints = []
    for new_jnt in new_joints:
        logging.info('{}- {}'.format(SPACE, new_jnt))

        old_jnt = new_jnt.replace(new, old)
        logging.info('{}- {}'.format(SPACE, old_jnt))

        logging.info('{}, {}'.format(new_jnt, old_jnt))

        if mc.objExists(old_jnt):
            for attr in ('t', 'r', 's', 'jo'):
                values = mc.getAttr('{}.{}'.format(old_jnt, attr))[0]
                logging.info('values: {}'.format(values))
                mc.setAttr('{}.{}'.format(new_jnt, attr), *values)
        else:
            logging.info('{}old_jnt {} is missing.'.format(SPACE, old_jnt))
            missing_old_joints.append(old_jnt)

    if missing_old_joints:
        logging.info('{} old joints are missing:'.format(
            len(missing_old_joints)))
        for jnt in missing_old_joints:
            logging.info('{}- {}'.format(SPACE, jnt))
