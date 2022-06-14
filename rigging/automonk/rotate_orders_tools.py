import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.utils.maya import rotate_orders

ROTATE_ORDERS_TABLE = {
    # 'c_belt_anim': 5,
    'c_head_anim': 5,
    'c_neck_anim': 5,
    'c_neck_1_anim': 5,
    'c_neck_2_anim': 5,
    'c_pelvis_anim': 5,
    'c_root_anim': 3,
    'c_spine_1_anim': 5,
    'c_spine_2_anim': 5,
    'c_spine_3_anim': 5,
    'l_arm_1_fk': 3,
    'l_arm_1_fk_anim': 3,
    # 'l_arm_1_ribbonJnt': 3,
    'l_arm_1_ribbonJnt': 0,
    # 'l_arm_2_skin1': 5,
    'l_eye_ffd_offset_null': 4,
    'l_foot_fk': 3,
    'l_foot_ik': 3,
    'l_foot_ik_anim': 3,
    'l_foot_skin': 3,
    # 'l_glovePart_anim': 5,
    # 'l_glovePart_anim_pose': 5,
    'l_hand_fk': 1,
    'l_hand_fk_anim': 1,
    # 'l_hand_ik': 5,
    'l_hand_ik': 1,
    'l_hand_ik_anim': 1,
    'l_hand_ik_anim_null': 5,
    'l_hand_ik_offset_anim': 5,
    'l_hand_skin': 1,
    'l_leg_3_fk': 3,
    'l_leg_3_fk_anim': 3,
    'l_leg_3_ik': 3,
    'l_leg_3_skin': 3,
    'l_leg_ik_anim_null': 3,
    'r_arm_1_fk': 3,
    'r_arm_1_fk_anim': 3,
    # 'r_arm_1_ribbonJnt': 3,
    'r_arm_1_ribbonJnt': 0,
    'r_arm_3_fk': 1,
    'l_arm_3_fk': 1,
    'r_arm_3_skin': 1,
    'l_arm_3_skin': 1,
    # 'r_arm_3_skin_jnt_null': 1,
    'r_arm_3_skin_jnt_null': 0,
    'l_arm_3_skin_jnt_null': 0,
    'r_eye_ffd_offset_null': 4,
    'r_foot_fk': 3,
    'r_foot_ik': 3,
    'r_foot_ik_anim': 3,
    'r_foot_skin': 3,
    # 'r_glovePart_anim': 5,
    # 'r_glovePart_anim_inf': 5,
    # 'r_glovePart_anim_pose': 5,
    'r_hand_fk': 1,
    'r_hand_fk_anim': 1,
    'r_hand_ik': 5,
    'r_hand_ik_anim': 1,
    'r_hand_ik_anim_null': 5,
    'r_hand_ik_offset_anim': 5,
    'r_hand_skin': 1,
    'r_leg_3_fk': 3,
    'r_leg_3_fk_anim': 3,
    'r_leg_3_ik': 3,
    'r_leg_3_skin': 3,
    'r_leg_ik_anim_null': 3,
    'l_arm_3_fk_anim': 1,
    'l_arm_3_skin_jnt_null': 1,
    'r_arm_3_fk_anim': 1,
    'r_arm_3_skin_jnt_null': 1,
    'l_arm_ik_fix_jnt': 1,
    'l_arm_3_ik': 1,
    'r_arm_ik_fix_jnt': 1,
    'r_arm_3_ik': 1,
}


def set_rotate_orders():
    LOGGER.info('Setting Automonk\'s rotate orders..')
    try:
        rotate_orders.set_rotate_orders(ROTATE_ORDERS_TABLE)
    except Exception as e:
        LOGGER.error('set_rotate_orders() function failed ({})'.format(str(e)))


def check_table():
    non_mirrorables = []
    for key, value in ROTATE_ORDERS_TABLE.iteritems():
        LOGGER.debug('- {}'.format(key))
        for side, mside in ('lr', 'rl'):
            if key.startswith(side):
                mirror = key.replace(side, mside, 1)
                LOGGER.debug('{}mirror: {}'.format(' ' * 4, mirror))
                if mirror not in ROTATE_ORDERS_TABLE.keys():
                    LOGGER.debug('{}does not exist!'.format(' ' * 4))
                    non_mirrorables.append(key)

    LOGGER.debug(non_mirrorables)


def blend_ro(ik, fk, skin, anim):
    """
    First select the ik, then the fk, the ribbonJnt and last the anm switch
    """
    ik, fk, skin, anim = pm.ls(ik, fk, skin, anim)
    LOGGER.debug('ik: {}'.format(ik))
    LOGGER.debug('fk: {}'.format(fk))
    LOGGER.debug('skin: {}'.format(skin))
    LOGGER.debug('anim: {}'.format(anim))

    node_name = ik.nodeName().replace('_ik', '_skin')
    ro_blend = pm.createNode(
        'blendColors', n='{}_rotOrder_blend'.format(node_name))
    connections = [
        (anim.ik, ro_blend.blender),
        (fk.rotateOrder, ro_blend.color2R),
        (ik.rotateOrder, ro_blend.color1R),
        (ro_blend.outputR, skin.rotateOrder),
    ]
    for src, dest in connections:
        pm.connectAttr(src, dest)


def blend_rotate_orders(indent=0):
    ind = Indent(indent)
    for side in 'lr':
        item_sets = [
            ('arm_1_ik', 'arm_1_fk', 'arm_1_ribbonJnt', 'arm_switch_anim'),
            ('arm_2_ik', 'arm_2_fk', 'arm_2_ribbonJnt', 'arm_switch_anim'),
            ('arm_3_ik', 'arm_3_fk', 'arm_3_skin', 'arm_switch_anim'),
            ('hand_ik', 'hand_fk', 'hand_skin', 'arm_switch_anim'),
            ('leg_1_ik', 'leg_1_fk', 'leg_1_ribbonJnt', 'leg_switch_anim'),
            ('leg_2_ik', 'leg_2_fk', 'leg_2_ribbonJnt', 'leg_switch_anim'),
            ('leg_3_ik', 'leg_3_fk', 'leg_3_skin', 'leg_switch_anim'),
            ('foot_ik', 'foot_fk', 'foot_skin', 'leg_switch_anim'),
            ('toes_ik', 'toes_fk', 'toes_skin', 'leg_switch_anim'),
            ('toes_tip_ik', 'toes_tip_fk', 'toes_tip_skin', 'leg_switch_anim'),
        ]
        for item_set in item_sets:
            sided_items = ['_'.join([side, part]) for part in item_set]
            LOGGER.debug('sided_items: {}'.format(sided_items))

            sided_pymel_instances = []
            for item in sided_items:
                try:
                    pymel_instance = pm.PyNode(item)
                    sided_pymel_instances.append(pymel_instance)
                    blend_ro(*sided_pymel_instances)
                except Exception as e:
                    sided_pymel_instances.append(False)
                    LOGGER.info('Skipping item_set: {}'.format(item_set))


def blend_rotate_orders_safe():
    try:
        blend_rotate_orders()
    except Exception as e:
        LOGGER.error('blend_rotate_orders() function failed ({})'.format(
            str(e)))
