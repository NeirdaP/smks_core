import maya.cmds


def list_items(input_data='', typ=None):
    return maya.cmds.ls(input_data, typ=typ)
