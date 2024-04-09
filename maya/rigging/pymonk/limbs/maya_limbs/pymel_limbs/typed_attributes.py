from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.utils.maya.attributes.attribute_types import (
    MayaAttributeTypes, CustomAttributTypes)


class BoolAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.BOOL
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class ShortAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.SHORT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short2Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.SHORT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short3Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.SHORT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class LongAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.LONG
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long2Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.LONG2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long3Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.LONG3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class FloatAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.FLOAT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float2Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.FLOAT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float3Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.FLOAT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)



class DoubleAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.DOUBLE
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double2Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.DOUBLE2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double3Attr(ModelAttribute):
    _TYPE = MayaAttributeTypes.DOUBLE3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class CompoundAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.COMPOUND
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class MultiAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.MULTI
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class StringAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.STRING
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class SeparatorAttr(ModelAttribute):
    _TYPE = CustomAttributTypes.SEPARATOR
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class EnumAttr(ModelAttribute):
    _TYPE = MayaAttributeTypes.ENUM
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)
