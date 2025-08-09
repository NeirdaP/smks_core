import maya.cmds


def run():
    for part in ('High', 'Low'):
        master_attr = ('c_teeth{}_anim.teethVisibility'.format(part))
        if maya.cmds.objExists(master_attr):
            maya.cmds.disconnectAttr(
                master_attr, 'c_teeth{}_msh_display_grp.v'.format(part))
            maya.cmds.connectAttr(
                master_attr, 'c_teeth{}_msh_display_grp.sx'.format(part))
            maya.cmds.connectAttr(
                master_attr, 'c_teeth{}_msh_display_grp.sy'.format(part))
            maya.cmds.connectAttr(
                master_attr, 'c_teeth{}_msh_display_grp.sz'.format(part))
