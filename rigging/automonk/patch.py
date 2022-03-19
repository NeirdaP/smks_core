import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import constraint, decorators
from smks_core.logging import LOGGER


def shoulder(side):
    LOGGER.info('Running shoulder({}) patch...'.format(side))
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


def hand(side):
    LOGGER.info('Running hand({}) patch...'.format(side))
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


def neck():
    LOGGER.info('Running neck() patch...')
    # Reparent Arm3 underneath Hand
    head_anim_null = 'c_head_anim_jnt_null'
    neck1_anim = 'c_neck_1_anim'
    neck2_null = 'c_neck_2_anim_jnt_null'
    neck2_anim = 'c_neck_2_anim'
    head_anim = 'c_head_anim'

    mc.parent(head_anim_null, neck1_anim)
    mc.parent(neck2_null, head_anim)
    for item in (neck2_null, neck2_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                mc.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        mc.setAttr('{}.v'.format(item), 0, lock=True)


def eyes():
    """
    Disconnect head_anim.scale from eye_aim_jnt.inverscale to avoid
    eye scale bug when scaling the head controller.
    """
    LOGGER.info('Running eyes() patch...')
    aim_jnts = mc.ls('?_eye_aim_jnt', type='transform')

    for jnt in aim_jnts:
        src = 'c_head_anim.scale'
        dest = '{}.inverseScale'.format(jnt)
        print('Diconnecting {} from {}...'.format(src, dest))
        mc.disconnectAttr(src, dest)


def create_super_master_from_offset_anim(offset_anim):
    """."""
    short_name = offset_anim.split('|')[-1]
    super_master = mc.spaceLocator(
        p=[0, 0, 0], name='{}_super_master'.format(short_name))[0]
    matrix = mc.xform(offset_anim, q=True, ws=True, matrix=True)
    mc.xform(super_master, ws=True, matrix=matrix)
    return super_master


@decorators.undoable
def patch_eye(
        offset_anim='joint1__offset_anim',
        lattice='joint1__ffdLattice',
        aim_pos_off_nulll='joint1__aim_position_offset_null',
        anim_grp='joint1__anim_grp'):
    """Patch an eye gneerated with amNurbsEye (MEL)."""
    super_master = create_super_master_from_offset_anim(offset_anim)
    for follower in (lattice, aim_pos_off_nulll, anim_grp):
        for constraint_type in ('parent', 'scale'):
            constraint.create_constraint(
                [super_master],
                follower,
                constraint_type,
                maintainOffset=True)


@decorators.undoable
def patch_limits(controller):
    """
    Enable limits on given controller and set Min and Max limit attributes
    keyable
    """
    LOGGER.debug('Patching {} limits...'.format(controller))
    # pm.transformLimits(controller, rx=(0, 0), erx=(1, 1))
    for axis in 'XY':
        for limit in ('min', 'max'):
            # pm.connectAttr(limit_attr, controller.minRotXLimit)
            limit_attr = pm.Attribute('{}.{}Rot{}Limit'.format(
                controller, limit, axis))
            limit_enable_attr = pm.Attribute('{}Enable'.format(limit_attr))
            limit_enable_attr.set(1)
            limit_attr.set(0, keyable=True)


@decorators.undoable
def patch_all_limits():
    for side in 'lr':
        for limb in ('arm', 'leg'):
            controller = pm.PyNode('{}_{}_2_fk_anim'.format(side, limb))
            LOGGER.debug('Patching {} limits...'.format(controller))
            patch_limits(controller)
