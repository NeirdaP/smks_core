from smks_core.logging import LOGGER
from smks_core.utils.maya import rotate_orders

ROTATE_ORDERS_TABLE = {
    # 'c_belt_anim': 5,
    'c_head_anim': 5,
    'c_neck_anim': 5,
    'c_pelvis_anim': 5,
    'c_root_anim': 3,
    'c_spine_1_anim': 5,
    'c_spine_2_anim': 5,
    'c_spine_3_anim': 5,
    'l_arm_1_fk': 3,
    'l_arm_1_fk_anim': 3,
    # 'l_arm_1_ribbonJnt': 3,
    'l_arm_1_ribbonJnt': 0,
    'l_arm_2_skin1': 5,
    'l_eye_ffd_offset_null': 4,
    'l_foot_fk': 3,
    'l_foot_ik': 3,
    'l_foot_ik_anim': 3,
    'l_foot_skin': 3,
    # 'l_glovePart_anim': 5,
    # 'l_glovePart_anim_pose': 5,
    'l_hand_fk': 1,
    'l_hand_fk_anim': 1,
    'l_hand_ik': 5,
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
    'r_arm_3_skin': 1,
    # 'r_arm_3_skin_jnt_null': 1,
    'r_arm_3_skin_jnt_null': 0,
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
}


def set_rotate_orders():
    LOGGER.info('Setting Automonk\'s rotate orders..')
    rotate_orders.set_rotate_orders(ROTATE_ORDERS_TABLE)


def check_table():
    non_mirrorables = []
    for key, value in ROTATE_ORDERS_TABLE.iteritems():
        print('- {}'.format(key))
        for side, mside in ('lr', 'rl'):
            if key.startswith(side):
                mirror = key.replace(side, mside, 1)
                print('{}mirror: {}'.format(' ' * 4, mirror))
                if mirror not in ROTATE_ORDERS_TABLE.keys():
                    print('{}does not exist!'.format(' ' * 4))
                    non_mirrorables.append(key)

    print non_mirrorables
