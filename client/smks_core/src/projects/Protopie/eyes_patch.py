
def karlab_patch():
    from maya import cmds

    # Eyes Patch from Ali Hamdam
    for obj in ['LocalEyelidRig_Eye', 'Eye']:
        for side in ['_L', '_R']:
            cmds.setAttr(obj + side + '.jo', 0, 0, 0, type='float3')
            cmds.setAttr(obj + side + '.rotateOrder', 0)


def supatch():
    from maya import cmds
    for side in 'LR':
        aim = '_'.join(['AimEye', side])
        new_up = cmds.duplicate(aim, n='_'.join(['UpEye', side]), rr=True)[0]
        cmds.parent(new_up, aim)
        cmds.xform(new_up, r=True, t=(0, 30, 0))
        aim_constraint = 'FKAimEye_{}_aimConstraint1'.format(side)
        cmds.setAttr('.'.join([aim_constraint, 'worldUpType']), 1)
        cmds.setAttr('.'.join([aim_constraint, 'upVector']), 0, 1, 0)
        cmds.aimConstraint(aim_constraint, e=True, worldUpObject=new_up)
        attr_name = 'up_display'
        cmds.addAttr(aim, attributeType='bool', longName=attr_name, k=True)
        display_attr = '.'.join([aim, attr_name])
        cmds.connectAttr(display_attr, '.'.join([new_up, 'v']))
