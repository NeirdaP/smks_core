from enum import Enum

from smks_core.src.maya.core.nodes.enums import MayaNode


class JointDisplayModes(Enum):
    BONE = 0
    MULTI_CHILD_AS_BOX = 1
    NONE = 2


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
