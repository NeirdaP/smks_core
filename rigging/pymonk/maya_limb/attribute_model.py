

class AttributeModel(str):
    """
    A custom subclass of str that that represents a Maya attribute, including
    it's name, type, and tooltip.

    This class extends the functionality of the built-in str class
    and allows for additional customization. It inherits all the
    properties and methods of str while providing its own custom methods.

    Properties:
        tooltip: allows to set or get the tooltip of the Attribute

    Methods:
        custom_method(): Returns the length of the string.

    Example usage:
        my_attribute_model = AttributeModel("skin_joints")
        my_attribute_model.tooltip = 'my_tooltip'
        print(my_attribute_model)           # Output: skin_joints
        print(my_attribute_model.tooltip)   # Output: 'my_tooltip'
    """
    _tooltip = None

    @property
    def tooltip(self):
        return self._tooltip

    @tooltip.setter
    def tooltip(self, text):
        if not isinstance(text, str):
            raise TypeError(f'Expected a text of type str, got: {type(text)}')
        self._tooltip = text
