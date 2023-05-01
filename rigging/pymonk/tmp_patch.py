import pymel.core as pm


# Post Pymonk Patch
pm.parentConstraint('pelvis_1_anim', 'spine_1_skin')
for side in 'lr':
    pm.setAttr(f'{side}_foot_ik_anim.parent_leader', 1)
    pm.parentConstraint(f'{side}_hand_1_skin',
                        f'{side}_arm_ribbon_leader_3_null', mo=True)
