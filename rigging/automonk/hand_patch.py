import maya.cmds as mc
from smks_core.logging import LOGGER


def hand_patch(side):
    LOGGER.info('Running hand_patch...')
    # Reparent Arm3 underneath Hand
    hand_null = '{}_hand_fk_anim_null'.format(side)
    arm2_anim = '{}_arm_2_fk_anim'.format(side)
    arm3_null = '{}_arm_3_fk_anim_null'.format(side)
    arm3_anim = '{}_arm_3_fk_anim'.format(side)
    hand_anim = '{}_hand_fk_anim'.format(side)

    mc.parent(hand_null, arm2_anim)
    mc.parent(arm3_null, hand_anim)
    for item in (arm3_null, arm3_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                mc.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        mc.setAttr('{}.v'.format(item), 0, lock=True)

    LOGGER.info('hand_patch Done.')
