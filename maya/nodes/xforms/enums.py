from enum import Enum


class MayaXform(Enum):
    TRANSFORM = 'transform'
    JOINT = 'joint'
    IK_HANDLE = 'ikHandle'


class MirrorMethod(Enum):
    MAYA_MIRROR_JOINT_BEHAVIOR = 0
    MAYA_MIRROR_JOINT_ORIENTATION = 1
    LEFT_HANDED_MIRROR = 2
