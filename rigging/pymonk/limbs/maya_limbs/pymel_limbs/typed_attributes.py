from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model import AttributeModel
from smks_core.utils.maya.attributes.attribute_types import MayaAttributeTypes


class BoolAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.BOOL
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class ShortAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Short2Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Short3Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class LongAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Long2Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Long3Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class FloatAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Float2Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Float3Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class DoubleAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Double2Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Double3Attr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class CompoundAttr(AttributeModel):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.COMPOUND
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class MultiAttr(AttributeModel):
    def __new__(cls, value, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.MULTI
        # instance._min_value = min_value
        # instance._max_value = max_value
        LOGGER.info(f'value: {value}')
        LOGGER.info(f'instance.keyable: {instance.keyable}')
        return instance


class StringAttr(AttributeModel):
    def __new__(cls, value, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.STRING
        # instance._min_value = min_value
        # instance._max_value = max_value
        return instance