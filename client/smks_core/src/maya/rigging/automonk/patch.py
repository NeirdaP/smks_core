# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.rigging.automonk.lib import PROP_OFFSET_ANIM
from smks_core.src.maya.rigging.automonk.tools import set_limits


def shoulder(side):
    LOGGER.info('Running shoulder({}) patch...'.format(side))
    # Fix shoulder twist
    first_ribbon_null = '{}_arm_ribbon1_first_anim_null'.format(side)
    clavicle_anim = '{}_clavicle_anim'.format(side)
    arm1_jnt = '{}_arm_1_ribbonJnt'.format(side)
    arm2_jnt = '{}_arm_2_ribbonJnt'.format(side)
    cmds.delete('{}_parentConstraint1'.format(first_ribbon_null))

    up_null = cmds.duplicate(
        first_ribbon_null, po=True, n='{}_arm_fix_up_null'.format(side))[0]
    sign = 1
    if side == 'r':
        sign = -1
    value = 15 * sign
    # cmds.setAttr('{}.ty'.format(up_null), value)
    cmds.move(0, 0, value, up_null, r=True, os=True, wd=True,)
    cmds.parent(up_null, clavicle_anim)
    cmds.aimConstraint(
        arm2_jnt, first_ribbon_null, aimVector=(sign, 0, 0),
        upVector=(0, 0, sign), worldUpType="object", worldUpObject=up_null)
    cmds.pointConstraint(arm1_jnt, first_ribbon_null)


# def hand(side):
#     LOGGER.info('Running hand({}) patch...'.format(side))
#     # Reparent Arm3 underneath Hand
#     hand_null = '{}_hand_fk_anim_null'.format(side)
#     arm2_anim = '{}_arm_2_fk_anim'.format(side)
#     arm3_null = '{}_arm_3_fk_anim_null'.format(side)
#     arm3_anim = '{}_arm_3_fk_anim'.format(side)
#     hand_anim = '{}_hand_fk_anim'.format(side)

#     cmds.parent(hand_null, arm2_anim)
#     cmds.parent(arm3_null, hand_anim)
#     for item in (arm3_null, arm3_anim):
#         for channel in ('t', 'r', 's'):
#             for axis in ('x', 'y', 'z'):
#                 cmds.setAttr(
#                     '{}.{}{}'.format(item, channel, axis), lock=True)
#         cmds.setAttr('{}.v'.format(item), 0, lock=True)


def hand():
    """
    Lock every keyable attr on a list of specific controllers and hide them
    """
    for side in 'lr':
        for limb in 'arm', 'leg':
            controllers = pm.ls(
                '{}_{}_3_fk_anim'.format(side, limb), type='transform')
            anim_set = pm.ls(
                '{}_{}_anim_set'.format(side, limb), type='objectSet')[0]
            joints = pm.ls(
                '{}_{}_3_skin'.format(side, limb), type='joint')

            if limb == 'arm':
                child_limb = 'hand'
                cmds.parent(
                    '{}_{}_fk_anim_null'.format(side, child_limb),
                    '{}_{}_2_fk_anim'.format(side, limb))
                cmds.parent(
                    '{}_{}_3_fk_anim_null'.format(side, limb),
                    '{}_{}_fk_anim'.format(side, child_limb))

            LOGGER.info('anim_set: {}'.format(anim_set))
            for item in controllers + joints:
                keyable_attrs = pm.listAttr(controllers, k=True)
                for attr in keyable_attrs:
                    pymel_attr = pm.Attribute('{}.{}'.format(item, attr))
                    pymel_attr.set(lock=True)
                for shape in item.getShapes():
                    shape.v.set(False)
                pm.sets(anim_set, rm=item)
                if '_anim' in item.nodeName():
                    pm.rename(item, item.nodeName().replace(
                        '_anim', '_ctrl_crv'))
                elif '_skin' in item.nodeName():
                    pm.rename(item, item.nodeName().replace('_skin', '_jnt'))


def neck():
    LOGGER.info('Running neck() patch...')
    # Reparent Arm3 underneath Hand
    head_anim_null = 'c_head_anim_jnt_null'
    neck1_anim = 'c_neck_1_anim'
    neck2_null = 'c_neck_2_anim_jnt_null'
    neck2_anim = 'c_neck_2_anim'
    head_anim = 'c_head_anim'

    cmds.parent(head_anim_null, neck1_anim)
    cmds.parent(neck2_null, head_anim)
    for item in (neck2_null, neck2_anim):
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                cmds.setAttr(
                    '{}.{}{}'.format(item, channel, axis), lock=True)
        cmds.setAttr('{}.v'.format(item), 0, lock=True)


def eyes():
    """
    Disconnect head_anim.scale from eye_aim_jnt.inverscale to avoid
    eye scale bug when scaling the head controller.
    """
    LOGGER.info('Running eyes() patch...')
    aim_jnts = cmds.ls('?_eye_aim_jnt', type='transform')

    for jnt in aim_jnts:
        src = 'c_head_anim.scale'
        dest = '{}.inverseScale'.format(jnt)
        print(('Diconnecting {} from {}...'.format(src, dest)))
        cmds.disconnectAttr(src, dest)


def remove_attributes_by_type(attributes_list, attribute_type):
    del_index = []
    for i, attr in enumerate(attributes_list):
        if not isinstance(attr, pm.Attribute):
            raise TypeError('Expected attribute of type {}, got {}.'.format(
                pm.Attribute, type(attr)))
        if attr.type() == attribute_type:
            del_index.append(i)

    for index in del_index:
        del(attributes_list[index])
    return attributes_list


def create_super_master_from_offset_anim(offset_anim):
    """."""
    short_name = offset_anim.split('|')[-1]
    super_master = cmds.spaceLocator(p=[0, 0, 0],
                                   name=f'{short_name}_super_master')[0]
    matrix = cmds.xform(offset_anim, q=True, ws=True, matrix=True)
    cmds.xform(super_master, ws=True, matrix=matrix)
    return super_master


@undoable
def all_limits():
    for side in 'lr':
        for limb in ('arm', 'leg'):
            try:
                controller = pm.PyNode('{}_{}_2_fk_anim'.format(side, limb))
                LOGGER.debug('Patching {} limits...'.format(controller))
                set_limits(controller)
            except Exception as e:
                LOGGER.error('An exception occurred during '
                             'patch.all_limits() function ({})'.format(str(e)))


def prop_offset():
    LOGGER.debug('Patching propOffset...')
    ref_matrix = pm.xform(PROP_OFFSET_ANIM, q=True, ws=True, matrix=True)
    prop_parents = pm.ls('*propOffset*parent')
    for prop_parent in prop_parents:
        pm.xform(prop_parent, ws=True, matrix=ref_matrix)
    LOGGER.debug('Patch propOffset Done.')


