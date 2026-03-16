from maya import cmds


joints = cmds.ls(sl=True)
first_jnt = joints[0]
last_jnt = joints[-1]

for jnt in joints[1: -1]:
    blend_node = cmds.createNode('blendColors', name='{}_blend'.format(jnt))
    cmds.connectAttr('.s'.format(first_jnt), 'color1'.format(blend_node))
    cmds.connectAttr('.s'.format(last_jnt), 'color2'.format(blend_node))
