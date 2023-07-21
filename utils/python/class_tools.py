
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
