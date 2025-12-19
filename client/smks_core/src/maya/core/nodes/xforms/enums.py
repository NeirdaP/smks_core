from enum import Enum


class MirrorMethod(Enum):
    MAYA_MIRROR_JOINT_BEHAVIOR = 0
    MAYA_MIRROR_JOINT_ORIENTATION = 1
    LEFT_HANDED_MIRROR = 2


class MirrorPlane(Enum):
    X = 'YZ'
    Y = 'XZ'
    Z = 'XY'
