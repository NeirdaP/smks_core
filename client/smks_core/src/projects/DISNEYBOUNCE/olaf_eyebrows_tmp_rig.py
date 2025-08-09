import maya.cmds as mc

joints = ms.ls(sl=True)
first_jnt = joints[0]
last_jnt = joints[-1]

for jnt in joints[1: -1]:
    blend_node = mc.createNode('blendColors', name='{}_blend'.format(jnt))
    mc.connectAttr('.s'.format(first_jnt), 'color1'.format(blend_node))
    mc.connectAttr('.s'.format(lasst_jnt), 'color2'.format(blend_node))


