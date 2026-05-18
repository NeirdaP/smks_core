from __future__ import annotations

from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.maths.constants import SHEAR_CHANNELS

from .attribute_types import (BoolAttr, ShortAttr, Short2Attr, Short3Attr,
                              LongAttr, Long2Attr, Long3Attr, FloatAttr,
                              Float2Attr, Float3Attr, DoubleAttr, Double2Attr,
                              Double3Attr, CompoundAttr, StringAttr,
                              MessageAttr, SeparatorAttr, EnumAttr)

# Local
from .enums import MayaAttributeType, AttributeType

DISPLAY_TYPES = ('Normal', 'Template', 'Reference')

NUMERIC_ATTRIBUTE_TYPES = (MayaAttributeType.BOOL,
                          MayaAttributeType.SHORT,
                          MayaAttributeType.SHORT2,
                          MayaAttributeType.SHORT3,
                          MayaAttributeType.LONG,
                          MayaAttributeType.LONG2,
                          MayaAttributeType.LONG3,
                          MayaAttributeType.FLOAT,
                          MayaAttributeType.FLOAT2,
                          MayaAttributeType.FLOAT3,
                          MayaAttributeType.DOUBLE,
                          MayaAttributeType.DOUBLE2,
                          MayaAttributeType.DOUBLE3,
                          MayaAttributeType.ENUM)

MULTI_ATTRIBUTE_TYPES = (MayaAttributeType.SHORT2,
                         MayaAttributeType.LONG2,
                         MayaAttributeType.FLOAT2,
                         MayaAttributeType.DOUBLE2,
                         MayaAttributeType.SHORT3,
                         MayaAttributeType.LONG3,
                         MayaAttributeType.FLOAT3,
                         MayaAttributeType.DOUBLE3,
                         # MayaAttributeType.COMPOUND  # Different from multi
                         )

ATTR_TYPES = (MayaAttributeType.DOUBLE, MayaAttributeType.FLOAT,
              MayaAttributeType.FLOAT3)

MULTI_TO_SIMPLE_TYPES = {attr_type: AttributeType(attr_type.value[:-1])
                         for attr_type in MULTI_ATTRIBUTE_TYPES
                         if attr_type.value[-1] in '23'}

# MULTI_TO_SIMPLE_TYPES[MayaAttributeType.COMPOUND] = MayaAttributeType.DOUBLE

MAYA_ATTRIBUTE_TO_PYTHON_TYPE = {MayaAttributeType.BOOL: bool,
                                 MayaAttributeType.SHORT: int,
                                 MayaAttributeType.LONG: int,
                                 MayaAttributeType.ENUM: int,
                                 MayaAttributeType.DOUBLE: float,
                                 MayaAttributeType.STRING: str,
                                 MayaAttributeType.STRING_ARRAY: [str]
                                 }

XFORMS_CHANNELS = tuple("trs")
XFORM_ATTRIBUTES = tuple([c + a for c in XFORMS_CHANNELS for a in AXES])
XFORM_ATTS_EXTENDED = XFORM_ATTRIBUTES + XFORMS_CHANNELS
JOINTS_XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTS_EXTENDED)
                                   + [f'jo{axis}' for axis in AXES] + ['jo'])
COLOR_CHANNELS = tuple('rgb')
FORBIDDEN_ATTRIBUTE_TYPES = ('Tdata', 'typed', )
FORBIDDEN_DATA_TYPES = ('TdataNumeric', 'double2')
RO_ATTR = 'rotateOrder'
VISIBILITY_ATTR = "visibility"
ROTATE_ORDERS = ['xyz',
                 'yzx',
                 'zxy',
                 'xzy',
                 'yxz',
                 'zyx']

NEW_ATTRIBUTE_SETTING_TYPES = {
    BoolAttr,
    ShortAttr,
    Short2Attr,
    Short3Attr,
    LongAttr,
    Long2Attr,
    Long3Attr,
    FloatAttr,
    Float2Attr,
    Float3Attr,
    DoubleAttr,
    Double2Attr,
    Double3Attr,
    CompoundAttr,
    MessageAttr,
    StringAttr,
    SeparatorAttr,
    EnumAttr,
}
NON_RESETABLE_ATTRIBUTE_TYPES = list(MULTI_ATTRIBUTE_TYPES) + ['string']
DECOMPOSED_MATRIX = ("t", "r", "s", "sh")

CHANNEL_AXES = {
    "sh": SHEAR_CHANNELS,
}
