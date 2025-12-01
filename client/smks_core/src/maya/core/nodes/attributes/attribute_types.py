from smks_core.src.maya.core.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.core.nodes.attributes.enums import (MayaAttributeType,
                                                            ExtendedAttributeType)


class BoolAttr(CustomAttribute):
    _TYPE = MayaAttributeType.BOOL
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class ShortAttr(CustomAttribute):
    _TYPE = MayaAttributeType.SHORT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short2Attr(CustomAttribute):
    _TYPE = MayaAttributeType.SHORT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short3Attr(CustomAttribute):
    _TYPE = MayaAttributeType.SHORT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class LongAttr(CustomAttribute):
    _TYPE = MayaAttributeType.LONG
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long2Attr(CustomAttribute):
    _TYPE = MayaAttributeType.LONG2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long3Attr(CustomAttribute):
    _TYPE = MayaAttributeType.LONG3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class FloatAttr(CustomAttribute):
    _TYPE = MayaAttributeType.FLOAT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float2Attr(CustomAttribute):
    _TYPE = MayaAttributeType.FLOAT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float3Attr(CustomAttribute):
    _TYPE = MayaAttributeType.FLOAT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)



class DoubleAttr(CustomAttribute):
    _TYPE = MayaAttributeType.DOUBLE
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double2Attr(CustomAttribute):
    _TYPE = MayaAttributeType.DOUBLE2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double3Attr(CustomAttribute):
    _TYPE = MayaAttributeType.DOUBLE3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class CompoundAttr(CustomAttribute):
    _TYPE = MayaAttributeType.COMPOUND
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class MultiAttr(CustomAttribute):
    _TYPE = MayaAttributeType.MULTI
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class StringAttr(CustomAttribute):
    _TYPE = MayaAttributeType.STRING
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class SeparatorAttr(CustomAttribute):
    _TYPE = ExtendedAttributeType.SEPARATOR
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class EnumAttr(CustomAttribute):
    _TYPE = MayaAttributeType.ENUM
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)
