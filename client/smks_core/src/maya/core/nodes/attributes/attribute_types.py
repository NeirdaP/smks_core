# Local Relative Imports
from .new_attribute_settings import NewAttributeSettings
from .enums import MayaAttributeType, CustomMayaAttributeType


class BoolAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.BOOL
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class ShortAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.SHORT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short2Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.SHORT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Short3Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.SHORT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class LongAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.LONG
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long2Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.LONG2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Long3Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.LONG3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class FloatAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.FLOAT
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float2Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.FLOAT2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Float3Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.FLOAT3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)



class DoubleAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.DOUBLE
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double2Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.DOUBLE2
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class Double3Attr(NewAttributeSettings):
    _TYPE = MayaAttributeType.DOUBLE3
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class CompoundAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.COMPOUND
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class MultiAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.MULTI
    # TODO - use real type (MESSAGE) instead of MayaAttrArg "multi"
    def __new__(cls, *args, **kwargs):
        kwargs["multi"] = True
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class StringAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.STRING
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class SeparatorAttr(NewAttributeSettings):
    _TYPE = CustomMayaAttributeType.SEPARATOR
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)


class EnumAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.ENUM
    def __new__(cls, *args, en: str, **kwargs):
        instance = super().__new__(cls, cls._TYPE, *args, **kwargs)
        instance._en = en
        return instance

    @property
    def en(self):
        return self._en

    def get_kwargs(self):
        kwargs = super().get_kwargs()
        kwargs["en"] = self.en
        return kwargs

class MessageAttr(NewAttributeSettings):
    _TYPE = MayaAttributeType.MESSAGE

    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, cls._TYPE, *args, **kwargs)
