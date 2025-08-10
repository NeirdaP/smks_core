from enum import Enum

from smks_core.src.maya.nodes.enums import MayaNode


class MayaXform(MayaNode):
    TRANSFORM = 'transform'
    JOINT = 'joint'
    IK_HANDLE = 'ikHandle'
    POINT_CONSTRAINT = 'pointConstraint'
    PARENT_CONSTRAINT = 'parentConstraint'
    ORIENT_CONSTRAINT = 'orientConstraint'
    AIM_CONSTRAINT = 'aimConstraint'
    SCALE_CONSTRAINT = 'scaleConstraint'
    aim_CONSTRAINT = 'aimConstraint'
    POLE_VECTOR_CONSTRAINT = 'poleVectorConstraint'


class MirrorMethod(Enum):
    MAYA_MIRROR_JOINT_BEHAVIOR = 0
    MAYA_MIRROR_JOINT_ORIENTATION = 1
    LEFT_HANDED_MIRROR = 2


class RotateOrder(Enum):
    XYZ = 'xyz'
    YZX = 'yzx'
    ZXY = 'zxy'
    XZY = 'xzy'
    YXZ = 'yxz'
    ZYX = 'zyx'


class MirrorPlane(Enum):
    X = 'YZ'
    Y = 'XZ'
    Z = 'XY'
