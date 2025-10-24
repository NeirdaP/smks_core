import maya.cmds as mc
from smks_core.src.smks_utils.logging import LOGGER


def set_ribbon_values():
    values = (
        .2,
        .9,
        1,
        .9,
        .2
    )

    for i in range(1, 6):
        mc.setAttr(
            'c_spine_ribbon1_system_grp.j{}ScaleBlend'.format(i),
            values[i - 1])


def patch_ours():

    # msh_grp
    try:
        mc.parent('mod:ours_grp', 'msh_grp')
    except Exception as e:
        print(e)

    # mod eyes
    eyes_meshes = ('mod:eye_lf_msh', 'mod:eye_rt_msh')
    for eye_msh in eyes_meshes:
        if mc.objExists(eye_msh):
            mc.setAttr('.'.join([eye_msh, 'v']), 0)

    # knee_patch
    for side in 'lr':
        mid_anims = mc.ls('{}_leg_mid0_anim'.format(side))
        if len(mid_anims) > 1:
            raise RuntimeError('More than 1 mid anim was found ({})'.format(
                mid_anims))
        mid_anim = mid_anims[0]
        mid_joint_name = mid_anim.replace('anim', 'skin')
        mc.select(clear=True)
        mid_joint = mc.joint(n=mid_joint_name)
        LOGGER.debug('mid_joint: {}'.format(mid_joint))
        mc.parent(mid_joint, mid_anim, r=True)

    set_ribbon_values()
