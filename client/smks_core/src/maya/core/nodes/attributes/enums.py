from enum import Enum


class MayaAttributeType(Enum):
    BOOL = "bool"
    SHORT = "short"
    SHORT2 = "short2"
    SHORT3 = "short3"
    LONG = "long"
    LONG2 = "long2"
    LONG3 = "long3"
    FLOAT = "float"
    FLOAT2 = "float2"
    FLOAT3 = "float3"
    DOUBLE = "double"
    DOUBLE2 = "double2"
    DOUBLE3 = "double3"
    COMPOUND = "compound"
    STRING = "string"
    STRING_ARRAY = "stringArray"
    ENUM = "enum"
    MESSAGE = "message"
    MULTI = "multi"  # Remove later and only use it as a MayaAttrArg


class CustomMayaAttributeType(Enum):
    SEPARATOR = "separator"


class MayaAttrArg(Enum):
    """Collection of arguments that can be passed to the addAttr command."""
    LN = 'ln'
    LONG_NAME = 'longName'
    NN = 'nn'
    AT = 'at'
    ATTRIBUTE_TYPE = 'attributeType'
    DT = 'dt'
    DATA_TYPE = 'dataType'
    EN = 'en'
    KEYABLE = 'keyable'
    HAS_MIN_VALUE = 'hasMinValue'
    MIN_VALUE ='minValue'
    HAS_MAX_VALUE ='hasMaxValue'
    MAX_VALUE ='maxValue'
    DV = 'dv'
    PARENT = 'parent'
    MULTI = "multi"


class DisplayType(Enum):
    NORMAL = 0
    TEMPLATE = 1
    REFERENCE = 2

    @classmethod
    def names(cls):
        return [name.capitalize() for name in cls.__members__]


class RotateOrder(Enum):
    XYZ = 0
    YZX = 1
    ZXY = 2
    XZY = 3
    YXZ = 4
    ZYX = 5


AttributeType = MayaAttributeType | CustomMayaAttributeType
