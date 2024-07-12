from enum import Enum

from smks_core.maya.axes import AXES

DISPLAY_TYPES = ('Normal', 'Template', 'Reference')


class MayaAttributeType:
    BOOL = 'bool'
    SHORT = 'short'
    SHORT2 = 'short2'
    SHORT3 = 'short3'
    LONG = 'long'
    LONG2 = 'long2'
    LONG3 = 'long3'
    FLOAT = 'float'
    FLOAT2 = 'float2'
    FLOAT3 = 'float3'
    DOUBLE = 'double'
    DOUBLE2 = 'double2'
    DOUBLE3 = 'double3'
    COMPOUND = 'compound'
    MULTI = 'multi'
    STRING = 'string'
    STRING_ARRAY = 'stringArray'
    ENUM = 'enum'


class CustomAttributeType(MayaAttributeType):
    SEPARATOR = 'separator'


MULTI_ATTRIBUTE_TYPES = (MayaAttributeType.SHORT2,
                         MayaAttributeType.LONG2,
                         MayaAttributeType.FLOAT2,
                         MayaAttributeType.DOUBLE2,
                         MayaAttributeType.SHORT3,
                         MayaAttributeType.LONG3,
                         MayaAttributeType.FLOAT3,
                         MayaAttributeType.DOUBLE3,
                         MayaAttributeType.COMPOUND)
ATTR_TYPES = (MayaAttributeType.DOUBLE, MayaAttributeType.FLOAT,
              MayaAttributeType.FLOAT3)

MULTI_TO_SIMPLE_TYPES = {attr_type: attr_type[:-1]
                         for attr_type in MULTI_ATTRIBUTE_TYPES
                         if attr_type[-1] in '23'}
MULTI_TO_SIMPLE_TYPES[MayaAttributeType.COMPOUND] = MayaAttributeType.DOUBLE

XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])
XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTRIBUTES) + list('trs'))
JOINTS_XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTS_EXTENDED)
                                   + [f'jo{axis}' for axis in AXES] + ['jo'])
CHANNELS = tuple('rgb')


class JointDisplayModes(Enum):
    BONE = 0
    MULTI_CHILD_AS_BOX = 1
    NONE = 2
