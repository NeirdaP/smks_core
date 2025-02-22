from enum import Enum


class MayaXform(Enum):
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
