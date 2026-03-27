# Local Relative Imports
from dataclasses import dataclass

from .new_attribute_settings import NewAttributeSettings
from .enums import MayaAttributeType, CustomMayaAttributeType, AttributeType

@dataclass(frozen=True, repr=False)
class BoolAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.BOOL


@dataclass(frozen=True, repr=False)
class ShortAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.SHORT


@dataclass(frozen=True, repr=False)
class Short2Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.SHORT2

@dataclass(frozen=True, repr=False)
class Short3Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.SHORT3


@dataclass(frozen=True, repr=False)
class LongAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.LONG


@dataclass(frozen=True, repr=False)
class Long2Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.LONG2


@dataclass(frozen=True, repr=False)
class Long3Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.LONG3


@dataclass(frozen=True, repr=False)
class FloatAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.FLOAT


@dataclass(frozen=True, repr=False)
class Float2Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.FLOAT2


@dataclass(frozen=True, repr=False)
class Float3Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.FLOAT3


@dataclass(frozen=True, repr=False)
class DoubleAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.DOUBLE


@dataclass(frozen=True, repr=False)
class Double2Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.DOUBLE2


@dataclass(frozen=True, repr=False)
class Double3Attr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.DOUBLE3


@dataclass(frozen=True, repr=False)
class CompoundAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.COMPOUND
    children: list[NewAttributeSettings] = None


@dataclass(frozen=True, repr=False)
class StringAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.STRING


@dataclass(frozen=True, repr=False)
class SeparatorAttr(NewAttributeSettings):
    attribute_type: AttributeType = CustomMayaAttributeType.SEPARATOR


@dataclass(frozen=True, repr=False)
class EnumAttr(NewAttributeSettings):
    en: str = None
    attribute_type: AttributeType = MayaAttributeType.ENUM


@dataclass(frozen=True, repr=False)
class MessageAttr(NewAttributeSettings):
    attribute_type: AttributeType = MayaAttributeType.MESSAGE
