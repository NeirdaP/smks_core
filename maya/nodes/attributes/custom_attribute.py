from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.enums import ExtendedAttributeType


class CustomAttribute(str):
    """
    A custom subclass of str that that represents a Maya attribute, including
    its name, type, and tooltip.

    This class extends the functionality of the built-in str class
    and adds extra properties such as tooltip, attribute_type,
    min_value, and max_value.

    Attributes:
        tooltip (str): Tooltip text associated with the string.
        attribute_type (str): Type of the attribute.
        min_value (int or float): Minimum allowed value.
        max_value (int or float): Maximum allowed value.

    Methods:
        - get_args: provides necessary arguments tu use with add_attr function.
        - get_kwargs: provides optional arguments dict to use with add_attr
        function.

    Example usage:
        my_string = CustomString("Hello, world!")
        print(my_string)                      # Output: Hello, world!
        print(my_string.tooltip)              # Output: None
        print(my_string.attribute_type)       # Output: None
        print(my_string.min_value)            # Output: None
        print(my_string.max_value)            # Output: None

        my_string_with_props = CustomString("Example",
                                            tooltip="This is an example",
                                            attribute_type="text",
                                            min_value=None,
                                            max_value=None)
        print(my_string_with_props)           # Output: Example
        print(my_string_with_props.tooltip)   # Output: This is an example
        print(my_string_with_props.attribute_type)  # Output: text
        print(my_string_with_props.min_value)  # Output: None
        print(my_string_with_props.max_value)  # Output: None
    """

    def __new__(cls,
                attribute_type: ExtendedAttributeType,
                value,
                min_value=None,
                max_value=None,
                keyable=False,
                dv=None,
                tooltip: str=None,
                lock: bool=False):
        instance = super().__new__(cls, value)
        instance._tooltip = tooltip
        instance._attribute_type = attribute_type
        instance._min_value = min_value
        instance._max_value = max_value
        LOGGER.info(f'setting keyable to {keyable} for value: {value}...')
        instance._keyable = keyable
        instance.dv = dv
        instance.lock = lock
        return instance

    @property
    def tooltip(self):
        return self._tooltip

    @property
    def attribute_type(self):
        return self._attribute_type

    @property
    def min_value(self):
        return self._min_value

    @property
    def max_value(self):
        return self._max_value

    @property
    def keyable(self):
        return self._keyable

    # @property
    # def dv(self):
    #     return self._dv
    #
    # @dv.setter
    # def dv(self, new_dv):
    #     self._dv = new_dv

    def get_args(self):
        return (self.attribute_type, )

    def get_kwargs(self):
        LOGGER.info(f'keyable: {self.keyable} for {self}')
        settings = (('min_value', self.min_value),
                    ('max_value', self.max_value),
                    ('dv', self.dv),
                    ('keyable', self.keyable))
        return {key: value for (key, value) in settings if value is not None}
