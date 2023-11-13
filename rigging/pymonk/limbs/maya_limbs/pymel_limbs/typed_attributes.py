from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attribute import ModelAttribute
from smks_core.utils.maya.attributes.attribute_types import MayaAttributeTypes


class BoolAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.BOOL
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class ShortAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Short2Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Short3Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.SHORT3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class LongAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Long2Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Long3Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.LONG3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class FloatAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Float2Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Float3Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.FLOAT3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class DoubleAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Double2Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE2
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class Double3Attr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.DOUBLE3
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class CompoundAttr(ModelAttribute):
    def __new__(cls, value, min_value=None, max_value=None, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.COMPOUND
        instance._min_value = min_value
        instance._max_value = max_value
        return instance


class MultiAttr(ModelAttribute):
    def __new__(cls, value, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.MULTI
        # instance._min_value = min_value
        # instance._max_value = max_value
        LOGGER.info(f'value: {value}')
        LOGGER.info(f'instance.keyable: {instance.keyable}')
        return instance


class StringAttr(ModelAttribute):
    def __new__(cls, value, tooltip=None):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = MayaAttributeTypes.STRING
        # instance._min_value = min_value
        # instance._max_value = max_value
        return instance