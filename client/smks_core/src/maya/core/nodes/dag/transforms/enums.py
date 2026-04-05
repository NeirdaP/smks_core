from enum import Enum

from smks_core.src.maya.core.nodes.enums import MayaNode


class JointDisplayModes(Enum):
    BONE = 0
    MULTI_CHILD_AS_BOX = 1
    NONE = 2


class MayaXform(MayaNode):
    GEOMETRY_CONSTRAINT = "geometryConstraint"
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


class LimbType(Enum):
    NONE = 0
    ROOT = 1
    HIP = 2
    KNEE = 3
    FOOT = 4
    TOE = 5
    SPINE = 6
    NECK = 7
    HEAD = 8
    COLLAR = 9
    SHOULDER = 10
    ELBOW = 11
    HAND = 12
    FINGER = 13
    THUMB = 14
    PROP_A = 15
    PROP_B = 16
    PROP_C = 17
    OTHER = 18
    INDEX_FINGER = 19
    MIDDLE_FINGER = 20
    RING_FINGER = 21
    PINKY_FINGER = 22
    EXTRA_FINGER = 23
    BIG_TOE = 24
    INDEX_TOE = 25
    MIDDLE_TOE = 26
    RING_TOE = 27
    PINKY_TOE = 28
    FOOT_THUMB = 29
