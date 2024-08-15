from smks_core.pymonk.assets.maya.limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.maya.attributes.enums import (MayaAttributeType)
from smks_core.maya.attributes.constants import CustomAttributeType


class BoolAttr(ModelAttribute):
    _TYPE = MayaAttributeType.BOOL
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class ShortAttr(ModelAttribute):
    _TYPE = MayaAttributeType.SHORT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short2Attr(ModelAttribute):
    _TYPE = MayaAttributeType.SHORT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short3Attr(ModelAttribute):
    _TYPE = MayaAttributeType.SHORT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class LongAttr(ModelAttribute):
    _TYPE = MayaAttributeType.LONG
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long2Attr(ModelAttribute):
    _TYPE = MayaAttributeType.LONG2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long3Attr(ModelAttribute):
    _TYPE = MayaAttributeType.LONG3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class FloatAttr(ModelAttribute):
    _TYPE = MayaAttributeType.FLOAT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float2Attr(ModelAttribute):
    _TYPE = MayaAttributeType.FLOAT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float3Attr(ModelAttribute):
    _TYPE = MayaAttributeType.FLOAT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)



class DoubleAttr(ModelAttribute):
    _TYPE = MayaAttributeType.DOUBLE
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double2Attr(ModelAttribute):
    _TYPE = MayaAttributeType.DOUBLE2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double3Attr(ModelAttribute):
    _TYPE = MayaAttributeType.DOUBLE3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class CompoundAttr(ModelAttribute):
    _TYPE = MayaAttributeType.COMPOUND
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class MultiAttr(ModelAttribute):
    _TYPE = MayaAttributeType.MULTI
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class StringAttr(ModelAttribute):
    _TYPE = MayaAttributeType.STRING
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class SeparatorAttr(ModelAttribute):
    _TYPE = CustomAttributeType.SEPARATOR
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class EnumAttr(ModelAttribute):
    _TYPE = MayaAttributeType.ENUM
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)
