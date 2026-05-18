from enum import Enum


class AttributeType(Enum):
    """Combined enum of all Maya attribute types (built-in + custom)."""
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
    # Custom types
    SEPARATOR = "separator"
    MATRIX = "matrix"


class _EnumViewMeta(type):
    """Metaclass making view classes iterable and isinstance-compatible."""
    def __iter__(cls):
        return (v for k, v in vars(cls).items()
                if isinstance(v, AttributeType))

    def __instancecheck__(cls, instance):
        return instance in tuple(cls)


class MayaAttributeType(metaclass=_EnumViewMeta):
    """View over built-in Maya attribute types in AttributeType."""
    BOOL = AttributeType.BOOL
    SHORT = AttributeType.SHORT
    SHORT2 = AttributeType.SHORT2
    SHORT3 = AttributeType.SHORT3
    LONG = AttributeType.LONG
    LONG2 = AttributeType.LONG2
    LONG3 = AttributeType.LONG3
    FLOAT = AttributeType.FLOAT
    FLOAT2 = AttributeType.FLOAT2
    FLOAT3 = AttributeType.FLOAT3
    DOUBLE = AttributeType.DOUBLE
    DOUBLE2 = AttributeType.DOUBLE2
    DOUBLE3 = AttributeType.DOUBLE3
    COMPOUND = AttributeType.COMPOUND
    STRING = AttributeType.STRING
    STRING_ARRAY = AttributeType.STRING_ARRAY
    ENUM = AttributeType.ENUM
    MESSAGE = AttributeType.MESSAGE
    MATRIX = AttributeType.MATRIX


class CustomMayaAttributeType(metaclass=_EnumViewMeta):
    """View over custom attribute types in AttributeType."""
    SEPARATOR = AttributeType.SEPARATOR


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
