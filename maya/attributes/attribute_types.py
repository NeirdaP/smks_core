from enum import Enum

from smks_core.maya.axes import AXES

DISPLAY_TYPES = ('Normal', 'Template', 'Reference')


class MayaAttributeTypes:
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


class CustomAttributeTypes:
    SEPARATOR = 'separator'


MULTI_ATTRIBUTE_TYPES = (MayaAttributeTypes.SHORT2,
                         MayaAttributeTypes.LONG2,
                         MayaAttributeTypes.FLOAT2,
                         MayaAttributeTypes.DOUBLE2,
                         MayaAttributeTypes.SHORT3,
                         MayaAttributeTypes.LONG3,
                         MayaAttributeTypes.FLOAT3,
                         MayaAttributeTypes.DOUBLE3,
                         MayaAttributeTypes.COMPOUND)
ATTR_TYPES = (MayaAttributeTypes.DOUBLE, MayaAttributeTypes.FLOAT,
              MayaAttributeTypes.FLOAT3)

MULTI_TO_SIMPLE_TYPES = {attr_type: attr_type[:-1]
                         for attr_type in MULTI_ATTRIBUTE_TYPES
                         if attr_type[-1] in '23'}
MULTI_TO_SIMPLE_TYPES[MayaAttributeTypes.COMPOUND] = MayaAttributeTypes.DOUBLE

XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])
XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTRIBUTES) + list('trs'))
JOINTS_XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTS_EXTENDED)
                                   + [f'jo{axis}' for axis in AXES] + ['jo'])
CHANNELS = tuple('rgb')


class JointDisplayModes(Enum):
    BONE = 0
    MULTI_CHILD_AS_BOX = 1
    NONE = 2
