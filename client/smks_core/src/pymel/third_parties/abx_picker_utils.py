from smks_core.src.pymel.core.switch_kinematics_utils import switch_kinematics


def switch_l_arm_kinematics(picker_prefix, switch_anim='l_arm_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_r_arm_kinematics(picker_prefix, switch_anim='r_arm_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_l_leg_kinematics(picker_prefix, switch_anim='l_leg_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))


def switch_r_leg_kinematics(picker_prefix, switch_anim='r_leg_switch_anim'):
    switch_kinematics('{}{}'.format(picker_prefix, switch_anim))
