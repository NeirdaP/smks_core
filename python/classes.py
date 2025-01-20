
def get_class_public_attrs(input_class):
    """
    Return a list of all public and non callable attributes of given input_class
    :param input_class: class type
    :type input_class: type
    :return: list of all public and non callable attributes
    :rtype: list
    """
    return [attr for attr in dir(input_class)
            if not callable(getattr(input_class, attr))
            and not attr.startswith('_')]


def get_class_public_attrs_value(input_class):
    return [getattr(input_class, attr)
            for attr in get_class_public_attrs(input_class)]


class Template:
    """
    Class docstring
    This class is only a template to show how to organize attributes
    """
    MY_PUBLIC_CONSTANT = True
    _MY_PRIVATE_CONSTANT = True

    def __init__(self):
        """Constructor"""
        pass

    # region Properties
    @property
    def my_property(self):
        return True
    # endregion

    # region Class Methods
    @classmethod
    def my_class_method(cls):
        pass
    # endregion

    # region Static Methods
    @staticmethod
    def my_static_method():
        pass
    # endregion

    # region Public Methods
    def my_public_method(self):
        pass
    # endregion

    # region Private Methods
    def my_private_method(self):
        pass
    # endregion

    # region Protected Methods
    def __my_dunder_method__(self):
        pass
    # endregion
