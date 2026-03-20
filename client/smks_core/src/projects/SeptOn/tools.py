from maya import cmds

from smks_core.src.pipe.constants import MSH_GRP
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
        cmds.setAttr(
            'c_spine_ribbon1_system_grp.j{}ScaleBlend'.format(i),
            values[i - 1])


def patch_ours():

    # msh_grp
    try:
        cmds.parent('mod:ours_grp', MSH_GRP)
    except Exception as e:
        print(e)

    # mod eyes
    eyes_meshes = ('mod:eye_lf_msh', 'mod:eye_rt_msh')
    for eye_msh in eyes_meshes:
        if cmds.objExists(eye_msh):
            cmds.setAttr('.'.join([eye_msh, 'v']), 0)

    # knee_patch
    for side in 'lr':
        mid_anims = cmds.ls('{}_leg_mid0_anim'.format(side))
        if len(mid_anims) > 1:
            raise RuntimeError('More than 1 mid anim was found ({})'.format(
                mid_anims))
        mid_anim = mid_anims[0]
        mid_joint_name = mid_anim.replace('anim', 'skin')
        cmds.select(clear=True)
        mid_joint = cmds.joint(n=mid_joint_name)
        LOGGER.debug('mid_joint: {}'.format(mid_joint))
        cmds.parent(mid_joint, mid_anim, r=True)

    set_ribbon_values()
