import maya.cmds as mc
from smks_core.logging import LOGGER


def run(side):
    LOGGER.info('running shoulder_twist_patch ({})'.format(side))
    # Fix shoulder twist
    first_ribbon_null = '{}_arm_ribbon1_first_anim_null'.format(side)
    clavicle_anim = '{}_clavicle_anim'.format(side)
    arm1_jnt = '{}_arm_1_ribbonJnt'.format(side)
    arm2_jnt = '{}_arm_2_ribbonJnt'.format(side)
    mc.delete('{}_parentConstraint1'.format(first_ribbon_null))

    up_null = mc.duplicate(
        first_ribbon_null, po=True, n='{}_arm_fix_up_null'.format(side))[0]
    sign = 1
    if side == 'r':
        sign = -1
    value = 15 * sign
    # mc.setAttr('{}.ty'.format(up_null), value)
    mc.move(0, 0, value, up_null, r=True, os=True, wd=True,)
    mc.parent(up_null, clavicle_anim)
    mc.aimConstraint(
        arm2_jnt, first_ribbon_null, aimVector=(sign, 0, 0),
        upVector=(0, 0, sign), worldUpType="object", worldUpObject=up_null)
    mc.pointConstraint(arm1_jnt, first_ribbon_null)
