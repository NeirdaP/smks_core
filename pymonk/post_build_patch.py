import pymel.core as pm

from smks_core.maya.constraints.tools.cmds import remove_constraints


def run():
    # Post Pymonk Patch
    spine_skin = 'spine_1_skin'
    remove_constraints(spine_skin)
    pm.parentConstraint('pelvis_1_anim', spine_skin, mo=True)
    for side in 'lr':
        foot_ik_anim = f'{side}_foot_ik_anim'
        parent_attribute = f'{foot_ik_anim}.parent_leader'
        print(f'Settings {parent_attribute} to 5...')
        pm.setAttr(parent_attribute, 5)
        pm.parentConstraint(f'{side}_hand_1_skin',
                            f'{side}_arm_ribbon_leader_3_null', mo=True)


def run_additional():
    pm.parentConstraint('teeth_low_rivet', 'tongue_1_null', mo=True)
    pm.parentConstraint('teeth_low_rivet', 'teethlow_1_null', mo=True)
    pm.parentConstraint('l_arm_follower_4_anim', 'l_sleeve_anim_grp', mo=True)
    pm.parentConstraint('r_arm_follower_4_anim', 'r_sleeve_anim_grp', mo=True)
