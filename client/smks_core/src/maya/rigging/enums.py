from enum import Enum

from smks_core.src.maya.core.nodes.xforms.enums import MayaXform


class RigMode:
    """RigModes used by the Pymonk SkinRigBuilder"""
    DEFAULT = 0
    PARENT_CONSTRAINT = 0
    CONNECTION = 1
    HIERARCHY = 2


class RigModeName(Enum):
    HIERARCHY = 'hierarchy'
    CONNECTION = 'connection'
    PARENT_CONSTRAINT = MayaXform.PARENT_CONSTRAINT.value
    POINT_CONSTRAINT = MayaXform.POINT_CONSTRAINT.value
    ORIENT_CONSTRAINT = MayaXform.ORIENT_CONSTRAINT.value
    POINT_AND_ORIENT = 'point_and_orient'


class AnimTypes:
    FK = 'fk'
    IK = 'ik'
    BLEND = 'blend'
    BEND = 'bend'
    MICRO = 'micro'
    SWITCH = 'switch'
    SPECIAL = 'special'


class Side:
    LEFT = 'left'
    RIGHT = 'right'
    CENTER = 'center'
