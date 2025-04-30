from maya import cmds as mc


def get_maya_version():
    return int(mc.about(version=True).split(' ', 1)[0])
