import pymel.core as pm


def run():
    pm.select(clear=True)
    pm.delete(pm.ls(type='scaleConstraint'))
    ref_out_jnt = pm.PyNode('Reference_anim_output_jnt')
    pm.scaleConstraint('Reference_anim', ref_out_jnt)
    pm.disconnectAttr(ref_out_jnt.scale, 'Hips_anim_output_jnt.inverseScale')

    # cmds.disconnectAttr('Hips_anim_output_jnt.scale', 'Hips.scale')

    # for side in ('Left', 'Right'):
    #     cmds.disconnectAttr(
    #         'Hips_anim_output_jnt.scale',
    #         '{}UpLeg_ik_jnt.inverseScale'.format(side))
