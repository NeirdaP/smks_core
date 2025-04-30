import pymel.core as pm

def set_parent_joints_to_rig_mode_1():
    """
    Function that allows to move joints that are parented under controllers
    under a newly created null, in order to operate a connection rig mode
    between former parent controller and joint
    """
    for skin_joint in pm.ls('?_belt_?_skin', type='joint'):
        print(skin_joint)
        anim = skin_joint.getParent()
        matrix = pm.xform(skin_joint, q=True, ws=True, m=True)
        null_name = f'{skin_joint}'.replace('_skin', '_skin_null')
        null = pm.createNode('transform', n=null_name,
                             parent='additional_system_grp')
        pm.xform(null, ws=True, m=matrix)
        pm.parent(skin_joint, null)
        for _ in 'trs':
            for axis in 'xyz':
                attr = f'{_}{axis}'
                pm.connectAttr(f'{anim}.{attr}', f'{skin_joint}.{attr}')
