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


def set_roll_bones(root):
    """
    ref_LeafLeftForeArmRoll1
    ref_LeftForeArm
    ref_LeftHand
    """
    roll_joints = mc.ls(mc.listConnections(root, p=False), type='joint')
    if not roll_joints:
        roll_joints = mc.listRelatives(root, ad=True, type='joint')
    if not roll_joints:
        raise RuntimeError('No roll joints could be found from {}'.format(
            roll_joints))
    for roll_jnt in roll_joints:
        if 'Roll' not in roll_jnt:
            logging.debug('ignoring item {}'.format(roll_jnt))
            continue
        logging.info('{}- {}'.format(SPACE, roll_jnt))
        parent_name = roll_jnt.replace('Leaf', '')
        parent_name = parent_name.replace('Roll1', '')
        logging.info('{}parent_name: {}'.format(SPACE * 2, parent_name))
        relative_parent = mc.listRelatives(roll_jnt, p=True)[0]
        logging.info('{}relative_parent: {}'.format(
            SPACE * 2, relative_parent))

        if parent_name != relative_parent:
            raise RuntimeError(
                'parent_name {} is different from relative_parent {}'.format(
                    parent_name, relative_parent))
        parent_jnt = parent_name
        logging.info('{}parent_jnt: {}'.format(SPACE * 2, parent_jnt))

        children = mc.listRelatives(parent_jnt, c=True)
        real_children = []
        for child in children:
            if child != roll_jnt:
                real_children.append(child)

        logging.info('{}real_children:'.format(SPACE * 2))
        for child in real_children:
            logging.info('{}- {}'.format(SPACE * 3, real_children))
        if len(real_children) > 1:
            raise RuntimeError('More than on real child has been found.')
        real_child = real_children[0]
        translate = mc.getAttr('{}.{}'.format(real_child, 't'))[0]
        logging.info('{}translate: {}'.format(SPACE * 2, translate))
        roll_translate = [float(_) * .5 for _ in translate]
        mc.setAttr('{}.{}'.format(roll_jnt, 't'), *roll_translate)
        mc.setAttr('{}.{}'.format(roll_jnt, 'jo'), *(0, 0, 0))
